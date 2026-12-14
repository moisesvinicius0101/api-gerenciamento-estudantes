

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CourseBase(BaseModel):

    title: str = Field(
        ..., min_length=1, max_length=100,
        json_schema_extra={"example": "Introdução ao Python"},
    )
    description: str = Field(..., json_schema_extra={"example": "Curso introdutório ao Python."})

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("O título do curso não pode ficar vazio.")
        return normalized

class CourseCreate(CourseBase):
    pass

class CourseUpdate(CourseBase):
    pass

class CourseResponse(CourseBase):
    id: int

    class Config:
        model_config = ConfigDict(from_attributes=True)