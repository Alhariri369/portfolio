"""Jinja2 templates, globals, URL/path helpers, and HTML response rendering."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from fastapi import Request
from fastapi.responses import Response
from fastapi.templating import Jinja2Templates
from markupsafe import Markup, escape

from app.core.config import APP_DIR, CF_ANALYTICS_TOKEN, SITE_URL
from app.core.i18n import _current_lang, get_lang, pick, pick_localized, t, translate
from app.utils.storage import public_url_base

STATIC_DIR = APP_DIR / "static"
TEMPLATES_DIR = APP_DIR / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

_AR_MONTHS = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]

_STATIC_VERSION_FILES = (
    "css/main.css",
    "js/main.js",
    "img/og.png",
    "img/favicon.svg",
    "img/favicon.png",
    "img/apple-touch-icon.png",
)
_static_version_cache: tuple[tuple[tuple[str, int, int], ...], str] | None = None


def asset_url(value: Any) -> str:
    """Turn a stored filename into a full R2 URL (or pass absolute URLs through)."""
    if not value:
        return ""
    value = str(value)
    if value.startswith(("http://", "https://", "/", "data:")):
        return value
    return f"{public_url_base()}/{value.lstrip('/')}"


def project_url(slug: str) -> str:
    """Language-aware URL for a project detail page."""
    prefix = "/ar" if _current_lang.get() == "ar" else ""
    return f"{prefix}/projects/{slug}"


def format_date(value: Any, lang: str | None = None) -> str:
    """Render a date as 'Feb 2026' (English) or 'فبراير 2026' (Arabic)."""
    if value is None:
        return ""
    lang = lang or _current_lang.get()
    if lang == "ar":
        return f"{_AR_MONTHS[value.month - 1]} {value.year}"
    return value.strftime("%b %Y")


_INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def render_inline_code(value: Any) -> Markup:
    """Escape text and convert inline Markdown backticks into <code> tags."""
    escaped = str(escape(str(value or "")))
    return Markup(_INLINE_CODE_RE.sub(r"<code>\1</code>", escaped))


templates.env.globals["t"] = t
templates.env.globals["pick"] = pick
templates.env.globals["asset_url"] = asset_url
templates.env.globals["project_url"] = project_url
templates.env.globals["format_date"] = format_date
templates.env.filters["inline_code"] = render_inline_code


def static_version() -> str:
    """Return a short deterministic content hash across static assets."""
    global _static_version_cache
    fingerprint_parts: list[tuple[str, int, int]] = []
    existing_paths: list[tuple[str, Path]] = []
    for rel in _STATIC_VERSION_FILES:
        path = STATIC_DIR / rel
        try:
            st = path.stat()
        except OSError:
            continue
        fingerprint_parts.append((rel, st.st_size, st.st_mtime_ns))
        existing_paths.append((rel, path))

    fingerprint = tuple(fingerprint_parts)
    if _static_version_cache is not None and _static_version_cache[0] == fingerprint:
        return _static_version_cache[1]

    digest = hashlib.sha256()
    for rel, path in existing_paths:
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        try:
            digest.update(path.read_bytes())
        except OSError:
            continue
        digest.update(b"\0")
    token = digest.hexdigest()[:8] or "1"
    _static_version_cache = (fingerprint, token)
    return token


def normalize_path(path: str) -> str:
    """Strip non-root trailing slashes for canonical consistency."""
    if not path or path == "/":
        return "/"
    return path.rstrip("/") or "/"


def lang_paths(path: str) -> tuple[str, str]:
    """Return (english_path, arabic_path) for a given path."""
    path = normalize_path(path)
    if path == "/ar":
        return "/", "/ar"
    if path.startswith("/ar/"):
        return path[3:], path
    if path == "/":
        return "/", "/ar"
    return path, "/ar" + path


def site_name(lang: str, profile: Any | None = None) -> str:
    """Return localized owner name from profile, with bilingual fallback."""
    if profile is not None:
        localized = pick_localized(profile, "name", lang).strip()
        if localized:
            return localized
    return "محمد الحريري" if lang == "ar" else "Mohammed Alhariri"


def render(
    request: Request,
    template_name: str,
    context: dict | None = None,
    status_code: int = 200,
    headers: dict | None = None,
) -> Response:
    """Render a Jinja2 template with standard bilingual SEO context defaults."""
    lang = get_lang(request)
    norm_path = normalize_path(request.url.path)
    en_path, ar_path = lang_paths(norm_path)

    ctx = dict(context or {})
    ctx.setdefault("profile", None)
    ctx.setdefault("lang", lang)
    ctx.setdefault("home_path", "/ar" if lang == "ar" else "/")
    ctx.setdefault("contact_action", "/ar/contact" if lang == "ar" else "/contact")
    ctx.setdefault("site_name", site_name(lang, ctx.get("profile")))
    ctx.setdefault("cf_analytics_token", CF_ANALYTICS_TOKEN)
    ctx.setdefault("title", translate("meta.title", lang))
    ctx.setdefault("meta_description", translate("meta.description", lang))
    ctx.setdefault("canonical", SITE_URL + norm_path)
    ctx.setdefault("alternate_en", SITE_URL + en_path)
    ctx.setdefault("alternate_ar", SITE_URL + ar_path)
    ctx.setdefault("switch_url", ar_path if lang == "en" else en_path)
    ctx.setdefault("og_type", "website")
    ctx.setdefault("og_image", f"{SITE_URL}/static/img/og.png?v={static_version()}")
    ctx.setdefault("og_image_width", 1200)
    ctx.setdefault("og_image_height", 630)
    ctx.setdefault("og_image_alt", translate("og.image_alt", lang))
    ctx.setdefault("static_v", static_version())
    ctx.setdefault("jsonld", None)
    ctx.setdefault("noindex", False)
    ctx.setdefault("has_testimonials", False)
    ctx.setdefault("breadcrumbs", [])
    ctx.setdefault("related_projects", [])

    response_headers = dict(headers or {})
    response_headers.setdefault("Content-Language", lang)
    if ctx["noindex"]:
        response_headers.setdefault("X-Robots-Tag", "noindex, nofollow")

    return templates.TemplateResponse(
        request, template_name, ctx, status_code=status_code, headers=response_headers
    )


def render_error(request: Request, status_code: int) -> Response:
    """Render localized 404 or 429 error pages (middleware sets robot/retry headers)."""
    lang = get_lang(request)
    name = site_name(lang)
    if status_code == 429:
        return render(
            request,
            "errors/429.html",
            {
                "title": f"{translate('errors.rate_limited_title', lang)} | {name}",
                "meta_description": translate("errors.rate_limited_message", lang),
                "noindex": True,
                "jsonld": None,
            },
            status_code=429,
        )
    return render(
        request,
        "errors/404.html",
        {
            "title": f"{translate('errors.not_found_title', lang)} | {name}",
            "meta_description": translate("errors.not_found_message", lang),
            "noindex": True,
            "jsonld": None,
        },
        status_code=404,
    )
