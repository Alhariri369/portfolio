"""Performance optimization tests: CDN cache headers, TTL cache invalidation, and LCP hints."""
from __future__ import annotations

import base64

import pytest

from app import queries
from app.models import Profile, Project, ProjectImage
from app.seed import seed


@pytest.fixture
def seeded_client(client, session_factory):
    session = session_factory()
    try:
        seed(session)
        first_project = session.query(Project).order_by(Project.featured.desc(), Project.sort_order, Project.title_en).first()
        if first_project is not None and not first_project.images:
            session.add(
                ProjectImage(
                    project_id=first_project.id,
                    url="https://images.hariri-dev.com/uploads/sample-home.png",
                    alt_en="Sample preview",
                    alt_ar="معاينة",
                    sort_order=0,
                )
            )
            session.commit()
    finally:
        session.close()
    return client


def _basic_auth_header(username: str = "admin", password: str = "test-secret") -> dict[str, str]:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


def test_cdn_cache_server_timing_and_immutable_static_headers(seeded_client):
    home = seeded_client.get("/")
    assert home.status_code == 200
    assert "app;dur=" in home.headers.get("server-timing", "")
    assert "s-maxage=3600" in home.headers.get("vercel-cdn-cache-control", "")
    assert "s-maxage=3600" in home.headers.get("cdn-cache-control", "")
    assert "stale-while-revalidate=86400" in home.headers.get("cache-control", "")

    static = seeded_client.get("/static/css/main.css")
    assert static.status_code == 200
    assert static.headers.get("cache-control") == "public, max-age=31536000, immutable"
    assert "immutable" in static.headers.get("vercel-cdn-cache-control", "")


def test_preconnect_and_lcp_project_thumbnail_priority(seeded_client):
    res = seeded_client.get("/")
    assert res.status_code == 200
    html = res.text
    assert '<link rel="preconnect" href="https://images.hariri-dev.com" crossorigin>' in html
    assert '<link rel="dns-prefetch" href="https://images.hariri-dev.com">' in html
    assert 'fetchpriority="high" decoding="async"' in html


def test_in_process_portfolio_cache_hits_and_clears_on_admin_write(
    seeded_client, session_factory, monkeypatch
):
    monkeypatch.setattr(queries, "PORTFOLIO_CACHE_TTL", 60)
    queries.clear_portfolio_cache()
    try:
        first_res = seeded_client.get("/")
        assert first_res.status_code == 200
        assert "Mohammed Alhariri" in first_res.text

        # Direct DB update should NOT appear while TTL cache is warm
        with session_factory() as s:
            profile = s.get(Profile, 1)
            assert profile is not None
            profile.name_en = "Cached Name Check"
            s.commit()

        cached_res = seeded_client.get("/")
        assert "Mohammed Alhariri" in cached_res.text
        assert "Cached Name Check" not in cached_res.text

        # Cache-backed project detail lookup still serves cleanly without errors
        detail_res = seeded_client.get("/projects/graduation-projects-platform")
        assert detail_res.status_code == 200

        # Non-GET/HEAD /admin request invalidates cache (use nonexistent subpath so
        # SQLAdmin does not query the unseeded global test engine).
        seeded_client.post(
            "/admin/cache-bust-test",
            headers=_basic_auth_header(),
            data={},
            follow_redirects=False,
        )
        fresh_res = seeded_client.get("/")
        assert "Cached Name Check" in fresh_res.text
    finally:
        queries.clear_portfolio_cache()
