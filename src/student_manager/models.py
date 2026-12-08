from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from student_manager.database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    group_id: Mapped[str] = mapped_column(String(50), index=True)
    average_grade: Mapped[float] = mapped_column(Float)
