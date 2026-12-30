"""HTTP middleware: admin auth, canonical redirects, request language, and headers."""
from __future__ import annotations

import time

from fastapi import Request
from fastapi.responses import RedirectResponse, Response

from app.admin import verify_basic_auth
from app.core.config import CANONICAL_HOST, SITE_URL
from app.core.i18n import _current_lang, get_lang
from app.core.templating import normalize_path
from app.queries import clear_portfolio_cache

_LOCAL_HOSTS = frozenset({"", "localhost", "127.0.0.1", "testserver"})


def _apply_security_headers(response: Response) -> Response:
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


def _handle_admin_request(request: Request) -> Response | None:
    if not verify_basic_auth(request):
        return Response(
            "Unauthorized",
            status_code=401,
            headers={
                "WWW-Authenticate": "Basic realm=portfolio-admin",
                "X-Robots-Tag": "noindex, nofollow",
                "Cache-Control": "no-store",
            },
        )
    if request.url.path in ("/admin", "/admin/"):
        return RedirectResponse(
            "/admin/dashboard",
            status_code=302,
            headers={
                "X-Robots-Tag": "noindex, nofollow",
                "Cache-Control": "no-store",
            },
        )
    return None


def _handle_canonical_redirect(request: Request) -> Response | None:
    path = request.url.path
    req_host = request.headers.get("host", "").split(":")[0].lower()

    # 1. Host canonicalization (www.<canonical_host> -> canonical SITE_URL)
    if (
        CANONICAL_HOST not in _LOCAL_HOSTS
        and not CANONICAL_HOST.startswith("www.")
        and req_host == f"www.{CANONICAL_HOST}"
    ):
        norm_path = normalize_path(path)
        target = f"{SITE_URL}{norm_path}"
        if request.url.query:
            target = f"{target}?{request.url.query}"
        return RedirectResponse(target, status_code=301)

    # 2. Permanent 301 trailing-slash normalization (replaces FastAPI's 307)
    if path != "/" and path.endswith("/") and not path.startswith("/static"):
        norm_path = normalize_path(path)
        target = f"{norm_path}?{request.url.query}" if request.url.query else norm_path
        return RedirectResponse(target, status_code=301)

    return None


def _apply_cache_and_robot_headers(request: Request, response: Response) -> None:
    path = request.url.path
    if path.startswith("/admin") or path == "/healthz":
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        response.headers["Cache-Control"] = "no-store"
    elif path.startswith("/static"):
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        response.headers["Vercel-CDN-Cache-Control"] = "public, s-maxage=31536000, immutable"
        response.headers["CDN-Cache-Control"] = "public, s-maxage=31536000, immutable"
    elif response.status_code in (404, 429):
        response.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
        response.headers["Cache-Control"] = "no-store"
        if response.status_code == 429:
            response.headers.setdefault("Retry-After", "3600")
    elif (
        request.method in ("GET", "HEAD")
        and response.status_code == 200
        and "sent" not in request.query_params
    ):
        response.headers.setdefault(
            "Cache-Control", "public, max-age=300, stale-while-revalidate=86400"
        )
        response.headers.setdefault(
            "Vercel-CDN-Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400"
        )
        response.headers.setdefault(
            "CDN-Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400"
        )
    else:
        response.headers.setdefault("Cache-Control", "no-store")


async def app_middleware(request: Request, call_next):
    path = request.url.path
    start = time.perf_counter()

    if path.startswith("/admin"):
        early = _handle_admin_request(request)
        if early is not None:
            return _apply_security_headers(early)
    elif request.method in ("GET", "HEAD"):
        early = _handle_canonical_redirect(request)
        if early is not None:
            return _apply_security_headers(early)

    token = _current_lang.set(get_lang(request))
    try:
        response = await call_next(request)
    finally:
        _current_lang.reset(token)

    if path.startswith("/admin") and request.method not in ("GET", "HEAD"):
        clear_portfolio_cache()

    duration_ms = (time.perf_counter() - start) * 1000.0
    response.headers.setdefault("Server-Timing", f"app;dur={duration_ms:.1f}")
    _apply_security_headers(response)
    _apply_cache_and_robot_headers(request, response)
    return response
