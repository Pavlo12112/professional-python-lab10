from pydantic import BaseModel, ConfigDict, Field


class StudentCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    group_id: str = Field(min_length=1, max_length=50)
    average_grade: float = Field(ge=0, le=100)


class StudentRead(StudentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class StudentMove(BaseModel):
    group_id: str = Field(min_length=1, max_length=50)


class GroupStatistics(BaseModel):
    group_id: str
    students_count: int
    average_grade: float
    best_student: StudentRead
