"""Shared SQLAlchemy queries for portfolio pages, crawler feeds, and contact form."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import os
import threading
import time

from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, selectinload

from app.core.config import DATABASE_URL
from app.models import (
    Certificate,
    ContactMessage,
    Education,
    Experience,
    Profile,
    Project,
    Skill,
    SocialLink,
    Testimonial,
)
from app.schemas import ContactForm


def _default_cache_ttl() -> int:
    raw = os.getenv("PORTFOLIO_CACHE_TTL")
    if raw is not None:
        try:
            return max(0, int(raw))
        except ValueError:
            pass
    return 0 if DATABASE_URL.startswith("sqlite") else 300


PORTFOLIO_CACHE_TTL = _default_cache_ttl()
_cache_lock = threading.Lock()
_portfolio_cache: tuple[float, "PortfolioData"] | None = None


def clear_portfolio_cache() -> None:
    """Clear the in-process portfolio data cache (called after admin writes)."""
    global _portfolio_cache
    with _cache_lock:
        _portfolio_cache = None


@dataclass
class PortfolioData:
    profile: Profile | None
    skills: list[Skill]
    experiences: list[Experience]
    education: list[Education]
    certificates: list[Certificate]
    projects: list[Project]
    testimonials: list[Testimonial]
    socials: list[SocialLink]


def _fetch_portfolio(
    db: Session,
    *,
    include_images: bool = True,
    include_testimonials: bool = True,
) -> PortfolioData:
    project_options = [selectinload(Project.skills)]
    if include_images:
        project_options.insert(0, selectinload(Project.images))

    testimonials = (
        list(db.scalars(select(Testimonial).where(Testimonial.published.is_(True))).all())
        if include_testimonials
        else []
    )

    return PortfolioData(
        profile=db.get(Profile, 1),
        skills=list(db.scalars(select(Skill).order_by(Skill.sort_order, Skill.name_en)).all()),
        experiences=list(
            db.scalars(
                select(Experience).order_by(Experience.sort_order, Experience.start_date.desc())
            ).all()
        ),
        education=list(db.scalars(select(Education).order_by(Education.start_date.desc())).all()),
        certificates=list(
            db.scalars(select(Certificate).order_by(Certificate.issue_date.desc())).all()
        ),
        projects=list(
            db.scalars(
                select(Project)
                .options(*project_options)
                .order_by(Project.featured.desc(), Project.sort_order, Project.title_en)
            )
            .unique()
            .all()
        ),
        testimonials=testimonials,
        socials=list(db.scalars(select(SocialLink).order_by(SocialLink.sort_order)).all()),
    )


def _with_stale_retry(db: Session, fn):
    """Retry once after disposing a stale pooled connection (e.g. Neon autosuspend)."""
    try:
        return fn()
    except OperationalError:
        db.rollback()
        bind = db.get_bind()
        if hasattr(bind, "dispose"):
            bind.dispose()
        return fn()


def load_portfolio(
    db: Session,
    *,
    include_images: bool = True,
    include_testimonials: bool = True,
) -> PortfolioData:
    """Load all portfolio sections in a consistent display order."""
    global _portfolio_cache
    ttl = PORTFOLIO_CACHE_TTL
    if ttl > 0:
        now = time.monotonic()
        with _cache_lock:
            if _portfolio_cache is not None and _portfolio_cache[0] > now:
                cached = _portfolio_cache[1]
                return PortfolioData(
                    profile=cached.profile,
                    skills=cached.skills,
                    experiences=cached.experiences,
                    education=cached.education,
                    certificates=cached.certificates,
                    projects=cached.projects,
                    testimonials=cached.testimonials if include_testimonials else [],
                    socials=cached.socials,
                )

        def _load_full():
            full = _fetch_portfolio(db, include_images=True, include_testimonials=True)
            db.expunge_all()
            return full

        data = _with_stale_retry(db, _load_full)
        with _cache_lock:
            _portfolio_cache = (time.monotonic() + ttl, data)
        return PortfolioData(
            profile=data.profile,
            skills=data.skills,
            experiences=data.experiences,
            education=data.education,
            certificates=data.certificates,
            projects=data.projects,
            testimonials=data.testimonials if include_testimonials else [],
            socials=data.socials,
        )

    return _with_stale_retry(
        db,
        lambda: _fetch_portfolio(
            db,
            include_images=include_images,
            include_testimonials=include_testimonials,
        ),
    )


def load_project_detail(
    db: Session, slug: str
) -> tuple[Project | None, Profile | None, bool, list[Project]]:
    """Load a project by slug plus profile, testimonial flag, and up to 3 related projects."""
    if PORTFOLIO_CACHE_TTL > 0:
        data = load_portfolio(db, include_images=True, include_testimonials=True)
        project = next((p for p in data.projects if p.slug == slug), None)
        if project is None:
            return None, None, False, []
        related_projects = [p for p in data.projects if p.id != project.id][:3]
        return project, data.profile, bool(data.testimonials), related_projects

    def _fetch_detail():
        project = db.scalar(
            select(Project)
            .where(Project.slug == slug)
            .options(selectinload(Project.images), selectinload(Project.skills))
        )
        if project is None:
            return None, None, False, []

        profile = db.get(Profile, 1)
        has_testimonials = (
            db.scalar(select(Testimonial.id).where(Testimonial.published.is_(True)).limit(1))
            is not None
        )
        related_projects = list(
            db.scalars(
                select(Project)
                .where(Project.id != project.id)
                .options(selectinload(Project.images), selectinload(Project.skills))
                .order_by(Project.featured.desc(), Project.sort_order, Project.title_en)
                .limit(3)
            )
            .unique()
            .all()
        )
        return project, profile, has_testimonials, related_projects

    return _with_stale_retry(db, _fetch_detail)


def group_skills(skills: list[Skill]) -> dict[str, list[Skill]]:
    """Group skills by category while preserving query order."""
    groups: dict[str, list[Skill]] = {}
    for skill in skills:
        groups.setdefault(skill.category or "", []).append(skill)
    return groups


def save_contact(db: Session, form: ContactForm, *, is_spam: bool) -> ContactMessage:
    """Persist a contact form submission and return the saved row."""
    message = ContactMessage(
        name=form.name,
        email=form.email,
        subject=form.subject,
        body=form.message,
        created_at=datetime.now(timezone.utc),
        is_spam=is_spam,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
