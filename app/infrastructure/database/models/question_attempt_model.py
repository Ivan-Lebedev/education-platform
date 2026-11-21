from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class QuestionAttemptModel(Base):
    """
    SQLAlchemy-модель сущности 'Попытка ответа на вопрос'.

    Attributes:
        id (str): УИН экземпляра модели.
        question_id (str): УИН вопроса, которому принадлежит попытка.
        student_id (str): УИН студента, которому принадлежит попытка.
        attempt_number (int): Порядковый номер попытки.
        selected_option_ids list[str]: УИН выбранных студентом вариантов ответов на вопрос.
        created_at (datetime): Дата и время попытки ответа на вопрос.
        result_status (str | None): Статус попытки.
        awarded_points (int | None): Начисленные баллы за попытку.
        checked_at (datetime | None): Дата и время проверки попытки.

        question (QuestionModel): Связь N:1. Вопрос, которому принадлежит попытка ответа на вопрос.
    """

    __tablename__ = 'question_attempts'

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey('questions.id', ondelete='CASCADE'))
    student_id: Mapped[str] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    attempt_number: Mapped[int] = mapped_column(Integer)
    selected_option_ids: Mapped[list[str]] = mapped_column(
        MutableList.as_mutable(JSON),
        default=list[str],
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    result_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    awarded_points: Mapped[int | None] = mapped_column(Integer, nullable=True)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    question = relationship('QuestionModel', back_populates='attempts')
