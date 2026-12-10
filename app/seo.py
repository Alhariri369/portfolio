"""SEO helpers (Open Graph, JSON-LD) and crawler routes (/sitemap.xml, /robots.txt, /llms.txt)."""
from __future__ import annotations

import re
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import SITE_URL
from app.core.db import get_db
from app.core.i18n import pick_localized, translate
from app.core.templating import asset_url, format_date, site_name, static_version
from app.models import Certificate, Education, Profile, Project, Skill, SocialLink
from app.queries import group_skills, load_portfolio

router = APIRouter()


def absolute_asset(value: Any) -> str:
    """Return an absolute URL for a stored upload (or pass full URLs through)."""
    if not value:
        return ""
    try:
        url = asset_url(value)
    except KeyError:
        return ""
    if not url:
        return ""
    if url.startswith(("http://", "https://")):
        return url
    return f"{SITE_URL}/{url.lstrip('/')}"


def og_image_meta(
    profile: Profile | None,
    lang: str,
    *,
    project: Project | None = None,
) -> tuple[str, int | None, int | None, str]:
    """Return (url, width, height, alt) for Open Graph / Twitter cards."""
    default_alt = translate("og.image_alt", lang)
    if project is not None and project.images:
        img_url = absolute_asset(project.images[0].url)
        if img_url:
            alt = (
                pick_localized(project.images[0], "alt", lang).strip()
                or pick_localized(project, "title", lang).strip()
                or default_alt
            )
            return img_url, None, None, alt
    if profile is not None and profile.og_image_url:
        custom_url = absolute_asset(profile.og_image_url)
        if custom_url:
            return custom_url, None, None, default_alt
    return f"{SITE_URL}/static/img/og.png?v={static_version()}", 1200, 630, default_alt


def truncate_text(text: str, limit: int = 160) -> str:
    """Clean markdown bullets/whitespace and trim at a word boundary."""
    lines = [re.sub(r"^\s*[-*•]\s+", "", line).strip() for line in (text or "").splitlines()]
    cleaned = re.sub(r"\s+", " ", " ".join(part for part in lines if part)).strip()
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[: max(limit - 1, 1)].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{cut}…" if cut else cleaned[:limit]


def home_title(profile: Profile | None, lang: str) -> str:
    if profile is None:
        return translate("meta.title", lang)
    name = pick_localized(profile, "name", lang).strip() or site_name(lang)
    role = pick_localized(profile, "title", lang).strip()
    return f"{name} | {role}" if role else translate("meta.title", lang)


def home_description(profile: Profile | None, lang: str) -> str:
    if profile is not None:
        text = (
            pick_localized(profile, "tagline", lang).strip()
            or pick_localized(profile, "summary", lang).strip()
        )
        if text:
            return truncate_text(text, 160)
    return translate("meta.description", lang)


def project_description(project: Project, lang: str) -> str:
    text = (
        pick_localized(project, "summary", lang).strip()
        or pick_localized(project, "description", lang).strip()
    )
    return truncate_text(text, 160) if text else translate("meta.description", lang)


def collect_same_as(profile: Profile | None, socials: list[SocialLink]) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()
    candidates: list[str] = []
    if profile is not None and profile.github_url:
        candidates.append(profile.github_url)
    candidates.extend(link.url for link in socials if link.url)
    for raw in candidates:
        url = raw.strip()
        if not url.startswith(("http://", "https://")):
            continue
        key = url.rstrip("/").lower()
        if key not in seen:
            seen.add(key)
            urls.append(url)
    return urls


def person_jsonld(
    profile: Profile | None,
    lang: str,
    *,
    skills: list[Skill] | None = None,
    education: list[Education] | None = None,
    certificates: list[Certificate] | None = None,
    socials: list[SocialLink] | None = None,
    full: bool = True,
) -> dict[str, Any]:
    other_lang = "en" if lang == "ar" else "ar"
    name = site_name(lang, profile)
    alt_name = site_name(other_lang, profile)

    person: dict[str, Any] = {
        "@type": "Person",
        "@id": f"{SITE_URL}/#person",
        "name": name,
        "url": SITE_URL,
    }
    if alt_name and alt_name != name:
        person["alternateName"] = alt_name
    if not full:
        return person

    person["knowsLanguage"] = ["en", "ar"]

    if profile is not None:
        job_title = pick_localized(profile, "title", lang).strip()
        if job_title:
            person["jobTitle"] = job_title
        desc = (
            pick_localized(profile, "summary", lang).strip()
            or pick_localized(profile, "tagline", lang).strip()
        )
        if desc:
            person["description"] = desc
        avatar = absolute_asset(profile.avatar_url)
        if avatar:
            person["image"] = avatar
        if profile.email and profile.email.strip():
            person["email"] = f"mailto:{profile.email.strip()}"
        location = pick_localized(profile, "location", lang).strip()
        if location:
            person["address"] = {"@type": "PostalAddress", "addressCountry": location}

    same_as = collect_same_as(profile, socials or [])
    if same_as:
        person["sameAs"] = same_as

    if skills:
        knows_about: list[str] = []
        seen_skills: set[str] = set()
        for skill in skills:
            label = pick_localized(skill, "name", lang).strip()
            if label and label.lower() not in seen_skills:
                seen_skills.add(label.lower())
                knows_about.append(label)
        if knows_about:
            person["knowsAbout"] = knows_about

    if education:
        alumni = [
            {"@type": "CollegeOrUniversity", "name": inst}
            for edu in education
            if (inst := pick_localized(edu, "institution", lang).strip())
        ]
        if alumni:
            person["alumniOf"] = alumni

    if certificates:
        creds = []
        for cert in certificates:
            cert_name = pick_localized(cert, "name", lang).strip()
            if not cert_name:
                continue
            cred: dict[str, Any] = {
                "@type": "EducationalOccupationalCredential",
                "name": cert_name,
            }
            issuer = pick_localized(cert, "issuer", lang).strip()
            if issuer:
                cred["recognizedBy"] = {"@type": "Organization", "name": issuer}
            if cert.url and cert.url.strip().startswith(("http://", "https://")):
                cred["url"] = cert.url.strip()
            creds.append(cred)
        if creds:
            person["hasCredential"] = creds

    return person


def home_jsonld(
    profile: Profile | None,
    lang: str,
    title: str,
    description: str,
    skills: list[Skill],
    education: list[Education],
    certificates: list[Certificate],
    socials: list[SocialLink],
) -> dict[str, Any]:
    page_url = SITE_URL + ("/ar" if lang == "ar" else "/")
    person = person_jsonld(
        profile,
        lang,
        skills=skills,
        education=education,
        certificates=certificates,
        socials=socials,
        full=True,
    )
    website: dict[str, Any] = {
        "@type": "WebSite",
        "@id": f"{SITE_URL}/#website",
        "name": site_name(lang, profile),
        "alternateName": "hariri-dev",
        "url": SITE_URL,
        "description": description,
        "inLanguage": ["en", "ar"],
        "publisher": {"@id": f"{SITE_URL}/#person"},
    }
    profile_page: dict[str, Any] = {
        "@type": "ProfilePage",
        "@id": f"{page_url}#profilepage",
        "url": page_url,
        "name": title,
        "description": description,
        "inLanguage": lang,
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
        "mainEntity": {"@id": f"{SITE_URL}/#person"},
    }
    return {"@context": "https://schema.org", "@graph": [profile_page, person, website]}


def project_jsonld(
    project: Project,
    profile: Profile | None,
    lang: str,
    project_title: str,
    description: str,
    project_path: str,
    breadcrumbs: list[dict[str, str]],
) -> dict[str, Any]:
    project_abs_url = SITE_URL + project_path
    breadcrumb_list: dict[str, Any] = {
        "@type": "BreadcrumbList",
        "@id": f"{project_abs_url}#breadcrumb",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": crumb["name"],
                "item": SITE_URL + crumb["url"],
            }
            for idx, crumb in enumerate(breadcrumbs, start=1)
        ],
    }

    schema_type = "SoftwareSourceCode" if (project.repo_url or project.skills) else "CreativeWork"
    project_node: dict[str, Any] = {
        "@type": schema_type,
        "@id": f"{project_abs_url}#project",
        "name": project_title,
        "description": description,
        "url": project_abs_url,
        "inLanguage": lang,
        "mainEntityOfPage": {"@type": "WebPage", "@id": project_abs_url},
        "author": {"@id": f"{SITE_URL}/#person"},
    }
    if project.repo_url and project.repo_url.strip().startswith(("http://", "https://")):
        project_node["codeRepository"] = project.repo_url.strip()
    if project.live_url and project.live_url.strip().startswith(("http://", "https://")):
        project_node["sameAs"] = project.live_url.strip()

    images = [url for img in project.images if (url := absolute_asset(img.url))]
    if images:
        project_node["image"] = images[0] if len(images) == 1 else images

    if project.skills:
        keywords = [
            label
            for skill in project.skills
            if (label := pick_localized(skill, "name", lang).strip())
        ]
        if keywords:
            project_node["keywords"] = keywords
        if schema_type == "SoftwareSourceCode":
            prog_langs = [
                label
                for skill in project.skills
                if (skill.category or "").strip().lower() == "languages"
                and (label := pick_localized(skill, "name", lang).strip())
            ]
            if prog_langs:
                project_node["programmingLanguage"] = (
                    prog_langs[0] if len(prog_langs) == 1 else prog_langs
                )

    person_ref = person_jsonld(profile, lang, full=False)
    return {"@context": "https://schema.org", "@graph": [breadcrumb_list, project_node, person_ref]}


@router.get("/sitemap.xml")
def sitemap(db: Session = Depends(get_db)):
    slugs = db.scalars(select(Project.slug).order_by(Project.sort_order, Project.slug)).all()
    pairs: list[tuple[str, str]] = [("/", "/ar")]
    pairs.extend((f"/projects/{slug}", f"/ar/projects/{slug}") for slug in slugs)

    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        ' xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for en_path, ar_path in pairs:
        en_url = SITE_URL + en_path
        ar_url = SITE_URL + ar_path
        en_attr = xml_escape(en_url, {'"': "&quot;"})
        ar_attr = xml_escape(ar_url, {'"': "&quot;"})
        for loc in (en_url, ar_url):
            body.append("  <url>")
            body.append(f"    <loc>{xml_escape(loc)}</loc>")
            body.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{en_attr}"/>')
            body.append(f'    <xhtml:link rel="alternate" hreflang="ar" href="{ar_attr}"/>')
            body.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{en_attr}"/>')
            body.append("  </url>")
    body.append("</urlset>")
    return Response(
        "\n".join(body) + "\n",
        media_type="application/xml; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/robots.txt")
def robots():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin\n"
        "Disallow: /healthz\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )
    return Response(
        body,
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.get("/llms.txt")
def llms_txt(db: Session = Depends(get_db)):
    """Machine-readable portfolio overview for AI search engines and agents."""
    data = load_portfolio(db, include_images=False, include_testimonials=False)
    profile = data.profile

    name_en = site_name("en", profile)
    name_ar = site_name("ar", profile)
    role_en = pick_localized(profile, "title", "en").strip() if profile else "Backend Developer"
    summary_en = (
        (pick_localized(profile, "summary", "en").strip() if profile else "")
        or (pick_localized(profile, "tagline", "en").strip() if profile else "")
        or translate("meta.description", "en")
    )
    location_en = pick_localized(profile, "location", "en").strip() if profile else ""

    lines: list[str] = [
        f"# {name_en} ({name_ar}) | {role_en}",
        "",
        f"> {summary_en}",
        "",
        "- Languages: English, Arabic (bilingual EN/AR RTL portfolio)",
    ]
    if location_en:
        lines.append(f"- Location: {location_en}")

    lines.extend([
        "",
        "## Key Pages",
        f"- [English Portfolio]({SITE_URL}/): Full bilingual portfolio overview, skills, experience, education, projects, and contact form.",
        f"- [Arabic Portfolio (RTL)]({SITE_URL}/ar): Arabic RTL version of the portfolio.",
        f"- [XML Sitemap]({SITE_URL}/sitemap.xml): Canonical EN/AR URL index with hreflang alternates.",
    ])

    if data.projects:
        lines.extend(["", "## Projects"])
        for proj in data.projects:
            p_title = pick_localized(proj, "title", "en").strip() or proj.slug
            p_summary = pick_localized(proj, "summary", "en").strip()
            p_url = f"{SITE_URL}/projects/{proj.slug}"
            p_ar_url = f"{SITE_URL}/ar/projects/{proj.slug}"
            stack = ", ".join(
                label
                for s in proj.skills
                if (label := pick_localized(s, "name", "en").strip())
            )
            entry = f"- [{p_title}]({p_url}) ([Arabic]({p_ar_url})): {p_summary}"
            if stack:
                entry += f" Stack: {stack}."
            if proj.repo_url:
                entry += f" Repo: {proj.repo_url}"
            if proj.live_url:
                entry += f" Live: {proj.live_url}"
            lines.append(entry)

    if data.skills:
        lines.extend(["", "## Skills"])
        for cat, group in group_skills(data.skills).items():
            names = ", ".join(s.name_en for s in group if s.name_en)
            if names:
                lines.append(f"- {cat or 'Other'}: {names}")

    if data.experiences:
        lines.extend(["", "## Experience"])
        for exp in data.experiences:
            start = format_date(exp.start_date, "en")
            end = "Present" if exp.is_current else format_date(exp.end_date, "en")
            loc = f" ({exp.location_en})" if exp.location_en else ""
            lines.append(f"- {exp.role_en} at {exp.company_en}{loc}, {start} - {end}")
            for raw_line in (exp.description_en or "").splitlines():
                cleaned = re.sub(r"^\s*[-*•]\s+", "", raw_line).strip()
                if cleaned:
                    lines.append(f"  - {cleaned}")

    if data.education or data.certificates:
        lines.extend(["", "## Education & Certificates"])
        for edu in data.education:
            start_y = edu.start_date.year if edu.start_date else ""
            end_y = edu.end_date.year if edu.end_date else ""
            lines.append(f"- {edu.degree_en}, {edu.institution_en} ({start_y}-{end_y})")
        for cert in data.certificates:
            issued = f" ({format_date(cert.issue_date, 'en')})" if cert.issue_date else ""
            link = f" - {cert.url}" if cert.url else ""
            lines.append(f"- {cert.name_en}, {cert.issuer_en}{issued}{link}")

    lines.extend(["", "## Contact & Profiles"])
    if profile and profile.email:
        lines.append(f"- Email: {profile.email}")
    lines.append(f"- Contact form: {SITE_URL}/#contact (Arabic: {SITE_URL}/ar#contact)")
    for url in collect_same_as(profile, data.socials):
        lines.append(f"- {url}")

    return Response(
        "\n".join(lines) + "\n",
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "public, max-age=3600"},
    )
