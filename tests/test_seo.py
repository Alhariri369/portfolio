"""SEO regression tests: metadata, canonical/hreflang, JSON-LD, sitemap, robots, llms.txt, headers, redirects."""
from __future__ import annotations

import base64
import html
import json
import re
import time
import xml.etree.ElementTree as ET
from unittest.mock import patch

import pytest

from app import models
from app.core.config import SITE_URL
from app.routes import RATE_LIMITS
from app.models import Profile, ProjectImage, SocialLink
from app.seed import seed


@pytest.fixture
def seeded_client(client, session_factory):
    """Return a TestClient backed by a freshly seeded DB."""
    session = session_factory()
    try:
        seed(session)
        # Add an extra social link to test Person.sameAs deduplication & aggregation.
        session.add(
            SocialLink(
                platform="LinkedIn",
                url="https://www.linkedin.com/in/alhariri369",
                sort_order=20,
            )
        )
        session.commit()
    finally:
        session.close()
    return client


def _extract_title(body: str) -> str:
    match = re.search(r"<title>(.*?)</title>", body, flags=re.DOTALL)
    assert match, "Missing <title> tag"
    return html.unescape(match.group(1)).strip()


def _extract_jsonld(body: str) -> list[dict]:
    scripts = re.findall(
        r'<script\s+type="application/ld\+json">(.*?)</script>',
        body,
        flags=re.DOTALL,
    )
    assert scripts, "Expected at least one <script type='application/ld+json'> block"
    return [json.loads(raw) for raw in scripts]


def _graph_by_type(doc: dict) -> dict[str, dict]:
    graph = doc.get("@graph", [])
    return {node["@type"]: node for node in graph if isinstance(node, dict) and "@type" in node}


def _basic_auth_header(username: str = "admin", password: str = "test-secret") -> dict[str, str]:
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    return {"Authorization": f"Basic {token}"}


# --------------------------------------------------------------------------- #
# Titles, descriptions, canonicals, hreflang, OG tags
# --------------------------------------------------------------------------- #
def test_home_en_and_ar_titles_and_meta(seeded_client):
    en_res = seeded_client.get("/")
    assert en_res.status_code == 200
    assert en_res.headers.get("content-language") == "en"
    assert "public" in en_res.headers.get("cache-control", "")
    assert "no-store" not in en_res.headers.get("cache-control", "")
    assert en_res.headers.get("x-content-type-options") == "nosniff"
    assert en_res.headers.get("referrer-policy") == "strict-origin-when-cross-origin"

    en_title = _extract_title(en_res.text)
    assert "Mohammed Alhariri" in en_title
    assert "محمد" not in en_title
    assert "—" not in en_title
    assert f'<link rel="canonical" href="{SITE_URL}/">' in en_res.text
    assert f'<link rel="alternate" hreflang="en" href="{SITE_URL}/">' in en_res.text
    assert f'<link rel="alternate" hreflang="ar" href="{SITE_URL}/ar">' in en_res.text
    assert f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">' in en_res.text
    assert '<meta property="og:site_name" content="Mohammed Alhariri">' in en_res.text
    assert '<meta property="og:image:width" content="1200">' in en_res.text
    assert '<meta property="og:image:height" content="630">' in en_res.text
    assert '<meta name="robots" content="noindex' not in en_res.text
    assert 'href="/llms.txt"' in en_res.text

    ar_res = seeded_client.get("/ar")
    assert ar_res.status_code == 200
    assert ar_res.headers.get("content-language") == "ar"
    ar_title = _extract_title(ar_res.text)
    assert "محمد الحريري" in ar_title
    assert "مطوّر خلفيات" not in ar_res.text
    assert "—" not in ar_title
    assert f'<link rel="canonical" href="{SITE_URL}/ar">' in ar_res.text
    assert f'<link rel="alternate" hreflang="en" href="{SITE_URL}/">' in ar_res.text
    assert f'<link rel="alternate" hreflang="ar" href="{SITE_URL}/ar">' in ar_res.text
    assert f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">' in ar_res.text
    assert '<meta property="og:site_name" content="محمد الحريري">' in ar_res.text


def test_home_sent_query_param_is_not_cached(seeded_client):
    res = seeded_client.get("/?sent=1")
    assert res.status_code == 200
    assert res.headers.get("cache-control") == "no-store"
    # Canonical still points to clean URL without ?sent=1
    assert f'<link rel="canonical" href="{SITE_URL}/">' in res.text


def test_og_image_skips_avatar_and_uses_default_1200x630(seeded_client, session_factory):
    session = session_factory()
    try:
        profile = session.get(Profile, 1)
        profile.avatar_url = "https://cdn.example.com/square-avatar.jpg"
        profile.og_image_url = None
        session.commit()
    finally:
        session.close()

    res = seeded_client.get("/")
    assert res.status_code == 200
    assert "square-avatar.jpg" not in re.search(
        r'<meta property="og:image" content="([^"]+)"', res.text
    ).group(1)
    assert "/static/img/og.png?v=" in res.text
    assert '<meta property="og:image:width" content="1200">' in res.text
    assert '<meta property="og:image:height" content="630">' in res.text

    # When custom og_image_url is uploaded, omit hardcoded 1200x630 dimensions.
    session = session_factory()
    try:
        profile = session.get(Profile, 1)
        profile.og_image_url = "https://cdn.example.com/custom-og.png"
        session.commit()
    finally:
        session.close()

    res2 = seeded_client.get("/")
    assert '<meta property="og:image" content="https://cdn.example.com/custom-og.png">' in res2.text
    assert 'property="og:image:width"' not in res2.text
    assert 'property="og:image:height"' not in res2.text


def test_project_detail_seo_and_jsonld(seeded_client, session_factory):
    # Attach a project image to verify OG image & SoftwareSourceCode.image
    session = session_factory()
    try:
        from sqlalchemy import select
        from app.models import Project

        proj = session.scalar(
            select(Project).where(Project.slug == "graduation-projects-platform")
        )
        session.add(
            ProjectImage(
                project_id=proj.id,
                url="https://cdn.example.com/grad-platform.png",
                alt_en="Graduation projects dashboard",
                alt_ar="لوحة تحكم مشاريع التخرج",
                sort_order=1,
            )
        )
        session.commit()
    finally:
        session.close()

    en_res = seeded_client.get("/projects/graduation-projects-platform")
    assert en_res.status_code == 200
    assert en_res.headers.get("content-language") == "en"
    assert "public" in en_res.headers.get("cache-control", "")

    title = _extract_title(en_res.text)
    assert "Platform for Managing Graduation Projects" in title
    assert "Mohammed Alhariri" in title
    assert "—" not in title
    assert (
        f'<link rel="canonical" href="{SITE_URL}/projects/graduation-projects-platform">'
        in en_res.text
    )
    assert (
        f'<link rel="alternate" hreflang="ar" href="{SITE_URL}/ar/projects/graduation-projects-platform">'
        in en_res.text
    )
    assert '<meta property="og:type" content="article">' in en_res.text
    assert '<meta property="og:image" content="https://cdn.example.com/grad-platform.png">' in en_res.text

    blocks = _extract_jsonld(en_res.text)
    nodes = _graph_by_type(blocks[0])
    assert "BreadcrumbList" in nodes
    assert "SoftwareSourceCode" in nodes
    assert "Person" in nodes
    crumbs = nodes["BreadcrumbList"]["itemListElement"]
    assert len(crumbs) == 3
    assert crumbs[0]["item"] == f"{SITE_URL}/"
    assert crumbs[2]["item"] == f"{SITE_URL}/projects/graduation-projects-platform"
    assert nodes["SoftwareSourceCode"]["author"] == {"@id": f"{SITE_URL}/#person"}
    assert "FastAPI" in nodes["SoftwareSourceCode"]["keywords"]

    ar_res = seeded_client.get("/ar/projects/graduation-projects-platform")
    assert ar_res.status_code == 200
    assert ar_res.headers.get("content-language") == "ar"
    assert (
        f'<link rel="canonical" href="{SITE_URL}/ar/projects/graduation-projects-platform">'
        in ar_res.text
    )


def test_home_jsonld_graph_structure(seeded_client):
    res = seeded_client.get("/")
    assert res.status_code == 200
    blocks = _extract_jsonld(res.text)
    nodes = _graph_by_type(blocks[0])

    assert "ProfilePage" in nodes
    assert "Person" in nodes
    assert "WebSite" in nodes

    profile_page = nodes["ProfilePage"]
    assert profile_page["url"] == f"{SITE_URL}/"
    assert profile_page["inLanguage"] == "en"
    assert profile_page["mainEntity"] == {"@id": f"{SITE_URL}/#person"}

    person = nodes["Person"]
    assert person["@id"] == f"{SITE_URL}/#person"
    assert person["name"] == "Mohammed Alhariri"
    assert person["alternateName"] == "محمد الحريري"
    assert person["email"] == "mailto:moh.alhariri369@gmail.com"
    assert "https://github.com/alhariri369" in person["sameAs"]
    assert "https://www.linkedin.com/in/alhariri369" in person["sameAs"]
    assert len(person["sameAs"]) == 2
    assert "Python" in person["knowsAbout"]
    assert "FastAPI" in person["knowsAbout"]
    assert any(a["name"] == "Seiyun University" for a in person["alumniOf"])
    assert len(person["hasCredential"]) >= 2

    website = nodes["WebSite"]
    assert website["@id"] == f"{SITE_URL}/#website"
    assert website["url"] == SITE_URL
    assert "potentialAction" not in website


# --------------------------------------------------------------------------- #
# Sitemap, Robots, LLMs.txt
# --------------------------------------------------------------------------- #
def test_sitemap_xml_valid_with_hreflang_alternates(seeded_client):
    res = seeded_client.get("/sitemap.xml")
    assert res.status_code == 200
    assert "application/xml" in res.headers.get("content-type", "")
    assert "public" in res.headers.get("cache-control", "")

    root = ET.fromstring(res.text)
    sm_ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    xhtml_ns = "{http://www.w3.org/1999/xhtml}"
    urls = root.findall(f"{sm_ns}url")
    # 2 homepages (en, ar) + 2 projects * 2 languages = 6 URLs
    assert len(urls) == 6

    locs = [u.find(f"{sm_ns}loc").text for u in urls]
    assert f"{SITE_URL}/" in locs
    assert f"{SITE_URL}/ar" in locs
    assert f"{SITE_URL}/projects/graduation-projects-platform" in locs
    assert f"{SITE_URL}/ar/projects/graduation-projects-platform" in locs

    for url_el in urls:
        links = url_el.findall(f"{xhtml_ns}link")
        hreflangs = {link.attrib["hreflang"]: link.attrib["href"] for link in links}
        assert set(hreflangs) == {"en", "ar", "x-default"}
        assert hreflangs["x-default"] == hreflangs["en"]
        loc = url_el.find(f"{sm_ns}loc").text
        assert loc in (hreflangs["en"], hreflangs["ar"])


def test_robots_txt_policy(seeded_client):
    res = seeded_client.get("/robots.txt")
    assert res.status_code == 200
    assert "text/plain" in res.headers.get("content-type", "")
    assert "public" in res.headers.get("cache-control", "")
    assert "User-agent: *" in res.text
    assert "Allow: /" in res.text
    assert "Disallow: /admin" in res.text
    assert "Disallow: /healthz" in res.text
    assert f"Sitemap: {SITE_URL}/sitemap.xml" in res.text


def test_llms_txt_live_db_summary(seeded_client):
    res = seeded_client.get("/llms.txt")
    assert res.status_code == 200
    assert "text/plain" in res.headers.get("content-type", "")
    assert "public" in res.headers.get("cache-control", "")
    assert "# Mohammed Alhariri" in res.text
    assert f"{SITE_URL}/projects/graduation-projects-platform" in res.text
    assert "FastAPI" in res.text
    assert "Seiyun University" in res.text
    assert "https://github.com/alhariri369" in res.text


# --------------------------------------------------------------------------- #
# Error pages, noindex, Retry-After, Admin, Healthz
# --------------------------------------------------------------------------- #
def test_404_page_has_noindex_no_canonical_and_error_title(seeded_client):
    res = seeded_client.get("/this-route-does-not-exist")
    assert res.status_code == 404
    assert res.headers.get("x-robots-tag") == "noindex, nofollow"
    assert res.headers.get("cache-control") == "no-store"
    assert res.headers.get("content-language") == "en"
    assert '<meta name="robots" content="noindex, follow">' in res.text
    assert 'rel="canonical"' not in res.text
    assert 'rel="alternate" hreflang=' not in res.text
    assert 'application/ld+json' not in res.text
    assert "Page not found" in _extract_title(res.text)


def test_429_rate_limit_headers_and_noindex(seeded_client):
    RATE_LIMITS.clear()
    payload = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "subject": "Hello",
        "message": "Testing rate limit SEO headers.",
        "website": "",
        "loaded_at": str(time.time() - 10),
    }
    try:
        with patch("app.routes.send_contact_email"):
            for _ in range(3):
                r = seeded_client.post("/contact", data=payload, follow_redirects=False)
                assert r.status_code == 303
            res = seeded_client.post("/contact", data=payload, follow_redirects=False)
    finally:
        RATE_LIMITS.clear()

    assert res.status_code == 429
    assert res.headers.get("x-robots-tag") == "noindex, nofollow"
    assert res.headers.get("retry-after") == "3600"
    assert res.headers.get("cache-control") == "no-store"
    assert '<meta name="robots" content="noindex, follow">' in res.text
    assert 'rel="canonical"' not in res.text


def test_contact_validation_error_sets_noindex(seeded_client):
    res = seeded_client.post(
        "/contact",
        data={"name": "", "email": "bad", "subject": "", "message": "", "website": "", "loaded_at": "0"},
        follow_redirects=False,
    )
    assert res.status_code == 200
    assert res.headers.get("x-robots-tag") == "noindex, nofollow"
    assert res.headers.get("cache-control") == "no-store"
    assert '<meta name="robots" content="noindex, follow">' in res.text
    assert 'rel="canonical"' not in res.text


def test_admin_and_healthz_noindex_and_auth_intact(seeded_client):
    unauth = seeded_client.get("/admin", follow_redirects=False)
    assert unauth.status_code == 401
    assert unauth.headers.get("x-robots-tag") == "noindex, nofollow"
    assert unauth.headers.get("cache-control") == "no-store"

    authed = seeded_client.get("/admin", headers=_basic_auth_header(), follow_redirects=False)
    assert authed.status_code == 302
    assert authed.headers["location"] == "/admin/dashboard"
    assert authed.headers.get("x-robots-tag") == "noindex, nofollow"
    assert authed.headers.get("cache-control") == "no-store"

    # /admin/ should still redirect to /admin/dashboard (NOT intercepted by trailing-slash 301)
    authed_slash = seeded_client.get("/admin/", headers=_basic_auth_header(), follow_redirects=False)
    assert authed_slash.status_code == 302
    assert authed_slash.headers["location"] == "/admin/dashboard"

    health = seeded_client.get("/healthz")
    assert health.status_code == 200
    assert health.text == "ok"
    assert health.headers.get("x-robots-tag") == "noindex, nofollow"
    assert health.headers.get("cache-control") == "no-store"


# --------------------------------------------------------------------------- #
# 301 Canonical Redirects (trailing slash + www -> apex)
# --------------------------------------------------------------------------- #
def test_trailing_slash_redirects_permanently_301(seeded_client):
    res = seeded_client.get("/ar/", follow_redirects=False)
    assert res.status_code == 301
    assert res.headers["location"] == "/ar"

    res2 = seeded_client.get("/projects/graduation-projects-platform/", follow_redirects=False)
    assert res2.status_code == 301
    assert res2.headers["location"] == "/projects/graduation-projects-platform"


def test_www_host_redirects_permanently_301_in_single_hop(seeded_client):
    res = seeded_client.get(
        "/ar/",
        headers={"host": "www.hariri-dev.com"},
        follow_redirects=False,
    )
    assert res.status_code == 301
    assert res.headers["location"] == f"{SITE_URL}/ar"

    res_root = seeded_client.get(
        "/",
        headers={"host": "www.hariri-dev.com"},
        follow_redirects=False,
    )
    assert res_root.status_code == 301
    assert res_root.headers["location"] == f"{SITE_URL}/"


def test_testimonials_nav_visibility_flag(seeded_client, session_factory):
    # No published testimonials -> nav omits #testimonials
    res_empty = seeded_client.get("/")
    assert 'href="/#testimonials"' not in res_empty.text

    # Add a published testimonial -> nav shows #testimonials on both home and project detail
    session = session_factory()
    try:
        session.add(
            models.Testimonial(
                author_en="Dr. Ahmed",
                author_ar="د. أحمد",
                role_en="Department Head",
                role_ar="رئيس القسم",
                text_en="Reliable backend engineering.",
                text_ar="هندسة خلفية موثوقة.",
                published=True,
            )
        )
        session.commit()
    finally:
        session.close()

    res_home = seeded_client.get("/")
    assert 'href="/#testimonials"' in res_home.text
    res_proj = seeded_client.get("/projects/graduation-projects-platform")
    assert 'href="/#testimonials"' in res_proj.text
