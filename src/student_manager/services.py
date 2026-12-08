import logging

from student_manager.models import Student
from student_manager.repositories import StudentRepository
from student_manager.schemas import GroupStatistics, StudentCreate, StudentRead

logger = logging.getLogger(__name__)


class StudentNotFoundError(Exception):
    """Raised when a student does not exist."""


class GroupNotFoundError(Exception):
    """Raised when a group has no students."""


class StudentService:
    """Business logic of the student accounting system."""

    def __init__(self, repository: StudentRepository) -> None:
        self._repo = repository

    def add_student(self, data: StudentCreate) -> Student:
        student = self._repo.add(data)
        logger.info("Student %s added to group %s", student.id, student.group_id)
        return student

    def get_student(self, student_id: int) -> Student:
        student = self._repo.get(student_id)
        if student is None:
            raise StudentNotFoundError(student_id)
        return student

    def list_students(
        self,
        group_id: str | None = None,
        search: str | None = None,
    ) -> list[Student]:
        return self._repo.list_students(group_id=group_id, search=search)

    def group_students(self, group_id: str) -> list[Student]:
        students = self._repo.list_students(group_id=group_id)
        if not students:
            raise GroupNotFoundError(group_id)
        return students

    def move_student(self, student_id: int, group_id: str) -> Student:
        student = self.get_student(student_id)
        logger.info("Moving student %s to group %s", student_id, group_id)
        return self._repo.update_group(student, group_id)

    def group_statistics(self, group_id: str) -> GroupStatistics:
        students = self.group_students(group_id)
        best = max(students, key=lambda s: s.average_grade)
        average = sum(s.average_grade for s in students) / len(students)
        return GroupStatistics(
            group_id=group_id,
            students_count=len(students),
            average_grade=round(average, 2),
            best_student=StudentRead.model_validate(best),
        )
