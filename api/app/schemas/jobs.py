from typing import Literal

from pydantic import Field

from .common import External, Fields, Text

Mode = Literal["remote", "hybrid", "onsite"]
Level = Literal["junior", "mid", "senior"]


class Job(Fields):
    startup_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,150}$")
    title: Text
    mode: Mode
    level: Level
    technologies: list[Text] = Field(min_length=1, max_length=40)
    application_url: External
