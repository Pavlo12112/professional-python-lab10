import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from student_manager.config import get_settings
from student_manager.database import get_session, init_db
from student_manager.logging_config import configure_logging
from student_manager.repositories import StudentRepository
from student_manager.schemas import (
    GroupStatistics,
    StudentCreate,
    StudentMove,
    StudentRead,
)
from student_manager.services import (
    GroupNotFoundError,
    StudentNotFoundError,
    StudentService,
)

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    logger.info("Student Manager started (%s)", settings.environment)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)


def get_service(
    session: Annotated[Session, Depends(get_session)],
) -> StudentService:
    return StudentService(StudentRepository(session))


ServiceDep = Annotated[StudentService, Depends(get_service)]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "environment": settings.environment}


@app.post(
    "/students",
    response_model=StudentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_student(data: StudentCreate, service: ServiceDep) -> StudentRead:
    return StudentRead.model_validate(service.add_student(data))


@app.get("/students", response_model=list[StudentRead])
def list_students(
    service: ServiceDep,
    search: Annotated[str | None, Query(description="Name or surname")] = None,
    group_id: str | None = None,
) -> list[StudentRead]:
    students = service.list_students(group_id=group_id, search=search)
    return [StudentRead.model_validate(s) for s in students]


@app.get("/students/{student_id}", response_model=StudentRead)
def get_student(student_id: int, service: ServiceDep) -> StudentRead:
    try:
        return StudentRead.model_validate(service.get_student(student_id))
    except StudentNotFoundError:
        raise HTTPException(status_code=404, detail="Student not found") from None


@app.patch("/students/{student_id}/group", response_model=StudentRead)
def move_student(
    student_id: int,
    data: StudentMove,
    service: ServiceDep,
) -> StudentRead:
    try:
        student = service.move_student(student_id, data.group_id)
    except StudentNotFoundError:
        raise HTTPException(status_code=404, detail="Student not found") from None
    return StudentRead.model_validate(student)


@app.get("/groups/{group_id}/students", response_model=list[StudentRead])
def group_students(group_id: str, service: ServiceDep) -> list[StudentRead]:
    try:
        students = service.group_students(group_id)
    except GroupNotFoundError:
        raise HTTPException(status_code=404, detail="Group not found") from None
    return [StudentRead.model_validate(s) for s in students]


@app.get("/groups/{group_id}/statistics", response_model=GroupStatistics)
def group_statistics(group_id: str, service: ServiceDep) -> GroupStatistics:
    try:
        return service.group_statistics(group_id)
    except GroupNotFoundError:
        raise HTTPException(status_code=404, detail="Group not found") from None
