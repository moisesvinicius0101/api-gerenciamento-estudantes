

from pydantic import BaseModel, ConfigDict, Field


class CourseBase(BaseModel):
    
    title: str = Field(..., json_schema_extra={"example": "Introdução ao Python"})
    description: str = Field(..., json_schema_extra={"example": "Curso introdutório ao Python."})

class CourseCreate(CourseBase):
    pass

class CourseUpdate(CourseBase):
    pass

class CourseResponse(CourseBase):
    id: int

    class Config:
        model_config = ConfigDict(from_attributes=True)