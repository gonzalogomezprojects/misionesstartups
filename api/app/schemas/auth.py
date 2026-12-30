from pydantic import BaseModel, Field


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=512)
