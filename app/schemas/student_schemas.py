

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from schemas.validation import validate_permanent_email, validate_person_name


class CourseInStudent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None = None


class StudentCreate(BaseModel):
    nome: str = Field(..., min_length=3, max_length=50)
    idade: int = Field(..., ge=0)
    email: EmailStr
    course_id: int | None = None   

    @field_validator("nome")
    @classmethod
    def name_must_contain_first_and_last_name(cls, value: str) -> str:
        return validate_person_name(value)

    @field_validator("email")
    @classmethod
    def email_must_be_permanent(cls, value: EmailStr) -> str:
        return validate_permanent_email(str(value))


class UpdateStudent(BaseModel):
    nome: str | None = Field(default=None, min_length=3, max_length=50)
    idade: int | None = Field(default=None, ge=0)
    email: EmailStr | None = None
    course_id: int | None = None   

    @field_validator("nome")
    @classmethod
    def name_must_contain_first_and_last_name(cls, value: str | None) -> str | None:
        return validate_person_name(value) if value is not None else None

    @field_validator("email")
    @classmethod
    def email_must_be_permanent(cls, value: EmailStr | None) -> str | None:
        return validate_permanent_email(str(value)) if value is not None else None


class ResponseStudent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    idade: int
    email: EmailStr
    course_id: int | None = None   
    course: CourseInStudent | None = None

