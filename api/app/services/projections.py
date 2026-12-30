"""Build HTTP data without exposing ORM columns through the API."""

from app.models import Job, Startup, StartupFounder
from app.schemas import FounderRequest, Profile, PublicFounder


def startup_profile(startup: Startup) -> dict:
    return Profile.model_validate(startup, from_attributes=True).model_dump(
        mode="json", exclude_none=True
    )


def job_payload(job: Job) -> dict:
    return {
        "startup_id": job.startup_id,
        "title": job.title,
        "description": job.description,
        "city": job.city,
        "mode": job.mode,
        "level": job.level,
        "technologies": [entry.name for entry in job.technologies],
        "application_url": job.application_url,
    }


def submitted_founders(startup: Startup) -> list[dict]:
    return [
        FounderRequest.model_validate(entry, from_attributes=True).model_dump(
            mode="json", exclude_none=True
        )
        for entry in startup.founder_requests
    ]


def public_founder(link: StartupFounder) -> dict:
    profile = link.founder
    return PublicFounder(
        id=profile.id,
        role=link.role,
        full_name=profile.full_name,
        photo_url=profile.photo_url,
        linkedin_url=profile.linkedin_url,
        github_url=profile.github_url,
        specialization=profile.specialization,
        professional_bio=profile.professional_bio,
    ).model_dump(mode="json", exclude_none=True)
