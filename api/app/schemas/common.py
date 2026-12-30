from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    StringConstraints,
)


def no_nul(value: str) -> str:
    # PostgreSQL cannot store a NUL in text columns.
    if "\x00" in value:
        raise ValueError("Text cannot contain NUL characters")
    return value


StoredText = Annotated[str, AfterValidator(no_nul)]
Text = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=150),
    AfterValidator(no_nul),
]


def https(url: HttpUrl) -> HttpUrl:
    if url.scheme != "https" or url.username or url.password:
        raise ValueError("Expected an HTTPS URL without credentials")
    return url


External = Annotated[HttpUrl, AfterValidator(https)]


class Fields(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    city: Text
    description: StoredText = Field(min_length=1, max_length=5000)
