from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .common import External, Fields, StoredText, Text


class Founder(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    full_name: Text
    role: Text
    photo_url: External | None = None
    linkedin_url: External | None = None
    github_url: External | None = None
    specialization: Text | None = None
    professional_bio: StoredText | None = Field(None, max_length=1000)


class FounderRequest(Founder):
    authorized: Literal[True]


class PublicFounder(Founder):
    id: str


class Profile(Fields):
    name: Text
    category: Text
    website: External | None = None

    logo_url: External | None = None
    linkedin_url: External | None = None
    instagram_url: External | None = None
    github_url: External | None = None
    short_description: Text | None = None
    stage: Text | None = None
    geographic_scope: Text | None = None
    founded_year: int | None = Field(None, ge=1800, le=2100)
    problem: StoredText | None = Field(None, max_length=5000)
    solution: StoredText | None = Field(None, max_length=5000)
    target_users: StoredText | None = Field(None, max_length=5000)
    value_proposition: StoredText | None = Field(None, max_length=5000)


class Startup(Profile):
    founders: list[FounderRequest] = Field(default_factory=list, max_length=15)


class PublicStartup(Profile):
    id: str
    slug: str
    active_jobs: int
    founders: list[PublicFounder]


class DirectoryPage(BaseModel):
    items: list[PublicStartup]
    total: int
    page: int
    page_size: int
