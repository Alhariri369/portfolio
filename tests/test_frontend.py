"""Frontend architecture & anti-slop regression tests."""
from __future__ import annotations

import pytest

from app.core.templating import render_inline_code
from app.seed import seed


@pytest.fixture
def seeded_client(client, session_factory):
    session = session_factory()
    try:
        seed(session)
        session.commit()
    finally:
        session.close()
    return client


def test_inline_code_filter_escapes_html_and_converts_backticks():
    rendered = str(render_inline_code("Uses `durrattarim.com` & <script>alert(1)</script>"))
    assert "<code>durrattarim.com</code>" in rendered
    assert "<script>" not in rendered
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
    assert "`" not in rendered


@pytest.mark.parametrize("path", ["/", "/ar"])
def test_home_hybrid_structure_and_mobile_drawer(seeded_client, path):
    res = seeded_client.get(path)
    assert res.status_code == 200
    body = res.text

    # Top-layer native modal drawer without redundant ARIA overrides
    assert '<dialog class="nav-drawer" id="nav-drawer" closedby="any"' in body
    assert 'aria-controls="nav-drawer"' in body
    assert 'id="nav-close"' in body
    assert 'role="dialog"' not in body
    assert 'aria-modal=' not in body

    # Proof-first homepage order
    idx_projects = body.index('id="projects"')
    idx_experience = body.index('id="experience"')
    idx_skills = body.index('id="skills"')
    idx_credentials = body.index('id="credentials"')
    idx_contact = body.index('id="contact"')
    assert idx_projects < idx_experience < idx_skills < idx_credentials < idx_contact

    # Clichés & generic placeholder removed
    assert "hero-avatar--placeholder" not in body
    assert "Hello, I'm" not in body
    assert "مرحبًا، أنا" not in body

    # Verbatim brand logo kept
    assert 'class="brand-logo"' in body
    assert "hariri<tspan" in body

    # Backticked tokens rendered as <code>, never raw backticks in description
    assert "<code>durrattarim.com</code>" in body
    assert "`durrattarim.com`" not in body


@pytest.mark.parametrize(
    "path",
    ["/projects/durrat-tarim-retail-app", "/ar/projects/durrat-tarim-retail-app"],
)
def test_project_detail_renders_inline_code(seeded_client, path):
    res = seeded_client.get(path)
    assert res.status_code == 200
    body = res.text
    assert "<code>durrattarim.com</code>" in body
    assert "<code>ImageKitStorage</code>" in body
    assert "<code>harden_postgres_rls</code>" in body
    assert "`ImageKitStorage`" not in body
