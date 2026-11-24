from sqlalchemy import JSON, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class ProgressModel(Base):
    """
    SQLAlchemy-модель сущности 'Прогресс'.

    Attributes:
        id (str): УИН экземпляра модели.
        student_id (str): УИН студента, которому принадлежит прогресс.
        course_id (str): УИН курса, внутри которого накапливается прогресс.
        completed_question_ids (list[str]): УИН решенных студентом вопросов.
        completed_section_ids (list[str]): УИН пройденных студентом разделов.
        completed_module_ids (list[str]): УИН пройденных студентом модулей.
        total_points (int): Общее количество заработанных баллов студентом.
    """

    __tablename__ = 'progress'
    __table_args__ = (
        UniqueConstraint('student_id', 'course_id', name='uq_progress_student_course'),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    course_id: Mapped[str] = mapped_column(ForeignKey('courses.id', ondelete='CASCADE'))
    completed_question_ids: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(JSON), default=list[str]
    )
    completed_section_ids: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(JSON), default=list[str]
    )
    completed_module_ids: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(JSON), default=list[str]
    )
    total_points: Mapped[int] = mapped_column(Integer, default=0)
