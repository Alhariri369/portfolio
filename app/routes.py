"""Public page routes, contact form submission, and health check."""
from __future__ import annotations

import logging
import time

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import EMAIL_FROM, EMAIL_TO
from app.core.db import get_db
from app.core.i18n import get_lang, pick_localized, translate, translate_optional
from app.core.templating import render, render_error, site_name
from app.queries import group_skills, load_portfolio, load_project_detail, save_contact
from app.schemas import ContactForm
from app.seo import (
    home_description,
    home_jsonld,
    home_title,
    og_image_meta,
    project_description,
    project_jsonld,
)
from app.utils.email import send_contact_email

logger = logging.getLogger(__name__)
router = APIRouter()

# Rate limit store: client IP -> list of recent submission timestamps (3/hour).
RATE_LIMITS: dict[str, list[float]] = {}


def _home_context(
    db: Session,
    lang: str,
    form_errors: dict | None = None,
    form_data: dict | None = None,
) -> dict:
    data = load_portfolio(db)
    title = home_title(data.profile, lang)
    meta_description = home_description(data.profile, lang)
    og_image, og_width, og_height, og_alt = og_image_meta(data.profile, lang)
    jsonld = home_jsonld(
        data.profile,
        lang,
        title,
        meta_description,
        data.skills,
        data.education,
        data.certificates,
        data.socials,
    )
    return {
        "profile": data.profile,
        "skills_by_category": group_skills(data.skills),
        "experiences": data.experiences,
        "education": data.education,
        "certificates": data.certificates,
        "projects": data.projects,
        "testimonials": data.testimonials,
        "has_testimonials": bool(data.testimonials),
        "socials": data.socials,
        "sent": False,
        "form_errors": form_errors or {},
        "form_data": form_data or {},
        "loaded_at": int(time.time()),
        "site_name": site_name(lang, data.profile),
        "title": title,
        "meta_description": meta_description,
        "og_image": og_image,
        "og_image_width": og_width,
        "og_image_height": og_height,
        "og_image_alt": og_alt,
        "jsonld": jsonld,
    }


def _format_errors(exc: ValidationError) -> dict[str, str]:
    errors: dict[str, str] = {}
    for err in exc.errors():
        field = ".".join(str(part) for part in err["loc"])
        errors.setdefault(field, f"contact.error.{field}")
    return errors


def _client_ip(request: Request) -> str:
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()
    xff = request.headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@router.get("/")
@router.get("/ar")
def home(request: Request, db: Session = Depends(get_db)):
    lang = get_lang(request)
    context = _home_context(db, lang)
    context["sent"] = request.query_params.get("sent") == "1"
    return render(request, "index.html", context)


@router.get("/projects/{slug}")
@router.get("/ar/projects/{slug}")
def project_detail(slug: str, request: Request, db: Session = Depends(get_db)):
    lang = get_lang(request)
    project, profile, has_testimonials, related_projects = load_project_detail(db, slug)
    if project is None:
        raise HTTPException(status_code=404)

    project_title = pick_localized(project, "title", lang).strip() or project.slug
    author_name = site_name(lang, profile)
    title = f"{project_title} | {author_name}"
    meta_description = project_description(project, lang)
    og_image, og_width, og_height, og_alt = og_image_meta(profile, lang, project=project)

    home_rel = "/ar" if lang == "ar" else "/"
    project_path = f"/ar/projects/{project.slug}" if lang == "ar" else f"/projects/{project.slug}"
    home_label = translate_optional(
        "breadcrumb.home", lang, "الرئيسية" if lang == "ar" else "Home"
    )
    projects_label = translate_optional(
        "breadcrumb.projects", lang, translate("nav.projects", lang)
    )
    breadcrumbs = [
        {"name": home_label, "url": home_rel},
        {"name": projects_label, "url": f"{home_rel}#projects"},
        {"name": project_title, "url": project_path},
    ]
    jsonld = project_jsonld(
        project,
        profile,
        lang,
        project_title,
        meta_description,
        project_path,
        breadcrumbs,
    )

    return render(
        request,
        "project_detail.html",
        {
            "project": project,
            "profile": profile,
            "site_name": author_name,
            "title": title,
            "meta_description": meta_description,
            "og_image": og_image,
            "og_image_width": og_width,
            "og_image_height": og_height,
            "og_image_alt": og_alt,
            "og_type": "article",
            "jsonld": jsonld,
            "has_testimonials": has_testimonials,
            "breadcrumbs": breadcrumbs,
            "related_projects": related_projects,
        },
    )


@router.post("/contact")
@router.post("/ar/contact")
async def contact(request: Request, db: Session = Depends(get_db)):
    lang = get_lang(request)
    home_rel = "/ar" if lang == "ar" else "/"
    form = await request.form()
    data = {key: value for key, value in form.items() if isinstance(value, str)}

    try:
        contact_form = ContactForm(**data)
    except ValidationError as exc:
        context = _home_context(db, lang, form_errors=_format_errors(exc), form_data=data)
        context["noindex"] = True
        return render(request, "index.html", context)

    # Honeypot -> record as spam, fake success, no email.
    if contact_form.website.strip():
        save_contact(db, contact_form, is_spam=True)
        return RedirectResponse(f"{home_rel}?sent=1", status_code=303)

    # Time-gate -> submitted before 2s elapsed is spam.
    try:
        loaded_at = float(contact_form.loaded_at) if contact_form.loaded_at else None
    except ValueError:
        loaded_at = None
    if loaded_at is None or (time.time() - loaded_at) < 2:
        save_contact(db, contact_form, is_spam=True)
        return RedirectResponse(f"{home_rel}?sent=1", status_code=303)

    # Rate limit: 3 submissions per hour per IP.
    ip = _client_ip(request)
    now = time.time()
    timestamps = RATE_LIMITS.setdefault(ip, [])
    timestamps[:] = [ts for ts in timestamps if now - ts < 3600]
    if len(timestamps) >= 3:
        return render_error(request, 429)
    timestamps.append(now)

    message = save_contact(db, contact_form, is_spam=False)

    subject_line = (
        f"Portfolio contact: {contact_form.subject}"
        if contact_form.subject
        else "Portfolio contact"
    )
    body = (
        f"Name: {contact_form.name}\n"
        f"Email: {contact_form.email}\n"
        f"Subject: {contact_form.subject or '-'}\n\n"
        f"{contact_form.message}"
    )
    try:
        send_contact_email(
            to=EMAIL_TO,
            from_=EMAIL_FROM,
            reply_to=contact_form.email,
            subject=subject_line,
            text=body,
        )
    except Exception:
        logger.exception("Failed to send contact email for message id=%s", message.id)

    return RedirectResponse(f"{home_rel}?sent=1", status_code=303)


@router.get("/healthz")
def healthz():
    return Response("ok", media_type="text/plain")
