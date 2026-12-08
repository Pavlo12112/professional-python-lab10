from sqlalchemy.orm import Session

from student_manager.repositories import StudentRepository
from student_manager.schemas import StudentCreate


def data(last_name: str, group_id: str = "ФЛ-11") -> StudentCreate:
    return StudentCreate(
        first_name="Іван",
        last_name=last_name,
        group_id=group_id,
        average_grade=75,
    )


def test_add_and_get(session: Session) -> None:
    repo = StudentRepository(session)
    student = repo.add(data("Шевченко"))
    assert repo.get(student.id) is student
    assert repo.get(12345) is None


def test_list_filters_by_group_and_search(session: Session) -> None:
    repo = StudentRepository(session)
    repo.add(data("Шевченко", "ФЛ-11"))
    repo.add(data("Мельник", "ФЛ-12"))
    assert len(repo.list_students()) == 2
    assert len(repo.list_students(group_id="ФЛ-12")) == 1
    assert repo.list_students(search="ШЕВ")[0].last_name == "Шевченко"


def test_update_group(session: Session) -> None:
    repo = StudentRepository(session)
    student = repo.add(data("Шевченко"))
    repo.update_group(student, "ФЛ-13")
    assert repo.get(student.id) is not None
    assert student.group_id == "ФЛ-13"
