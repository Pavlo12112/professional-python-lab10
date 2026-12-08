from sqlalchemy import select
from sqlalchemy.orm import Session

from student_manager.models import Student
from student_manager.schemas import StudentCreate


class StudentRepository:
    """Persistence layer for students."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, data: StudentCreate) -> Student:
        student = Student(**data.model_dump())
        self._session.add(student)
        self._session.commit()
        return student

    def get(self, student_id: int) -> Student | None:
        return self._session.get(Student, student_id)

    def list_students(
        self,
        group_id: str | None = None,
        search: str | None = None,
    ) -> list[Student]:
        stmt = select(Student).order_by(Student.id)
        if group_id is not None:
            stmt = stmt.where(Student.group_id == group_id)
        students = list(self._session.scalars(stmt))
        if search:
            needle = search.casefold()
            students = [
                s
                for s in students
                if needle in s.first_name.casefold() or needle in s.last_name.casefold()
            ]
        return students

    def update_group(self, student: Student, group_id: str) -> Student:
        student.group_id = group_id
        self._session.commit()
        return student
