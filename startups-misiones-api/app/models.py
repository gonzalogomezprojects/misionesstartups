from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    StringConstraints,
)

Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)
]
Mode = Literal["remote", "hybrid", "onsite"]
Level = Literal["junior", "mid", "senior"]
Status = Literal["pending", "approved", "rejected"]


def https(url: HttpUrl) -> HttpUrl:
    if url.scheme != "https" or url.username or url.password:
        raise ValueError("Expected an HTTPS URL without credentials")
    return url


External = Annotated[HttpUrl, AfterValidator(https)]


class Fields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    city: Text
    description: str = Field(min_length=1, max_length=5000)


class Founder(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    full_name: Text
    role: Text
    photo_url: External | None = None
    linkedin_url: External | None = None
    github_url: External | None = None
    specialization: Text | None = None
    professional_bio: str | None = Field(None, max_length=1000)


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
    problem: str | None = Field(None, max_length=5000)
    solution: str | None = Field(None, max_length=5000)
    target_users: str | None = Field(None, max_length=5000)
    value_proposition: str | None = Field(None, max_length=5000)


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


class Job(Fields):
    startup_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,150}$")
    title: Text
    mode: Mode
    level: Level
    technologies: list[Text] = Field(min_length=1, max_length=40)
    application_url: External


class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    contact_email: EmailStr = Field(max_length=254)


class StartupSubmission(Contact):
    type: Literal["startup"]
    payload: Startup


class JobSubmission(Contact):
    type: Literal["job"]
    payload: Job


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=512)
