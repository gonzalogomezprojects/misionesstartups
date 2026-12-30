from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .jobs import Job
from .startups import Startup

Status = Literal["pending", "approved", "rejected"]


class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    contact_email: EmailStr = Field(max_length=254)


class StartupSubmission(Contact):
    type: Literal["startup"]
    payload: Startup


class JobSubmission(Contact):
    type: Literal["job"]
    payload: Job
