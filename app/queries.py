"""Shared SQLAlchemy queries for portfolio pages, crawler feeds, and contact form."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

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


def load_portfolio(
    db: Session,
    *,
    include_images: bool = True,
    include_testimonials: bool = True,
) -> PortfolioData:
    """Load all portfolio sections in a consistent display order."""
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


def load_project_detail(
    db: Session, slug: str
) -> tuple[Project | None, Profile | None, bool, list[Project]]:
    """Load a project by slug plus profile, testimonial flag, and up to 3 related projects."""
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
