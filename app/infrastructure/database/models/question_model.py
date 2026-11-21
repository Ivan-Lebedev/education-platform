from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base


class QuestionModel(Base):
    """
    SQLAlchemy-модель сущности 'Вопрос'.

    Attributes:
        id (str): УИН экземпляра модели.
        section_id (str): УИН раздела, которому принадлежит вопрос.
        text (str): Формулировка вопроса.
        position (int): Порядковый номер вопроса внутри раздела.
        question_type (str): Тип вопроса.
        max_attempts (int): Количество разрешенных попыток ответа.
        reward_points (int): Количество учебных баллов, получаемых студентом за верный ответ.

        section (SectionModel): Связь N:1. Раздел, которому принадлежит вопрос.
        answer_option (list[AnswerOptionModel]): Связь 1:N. Варианты ответа на вопрос.
        attempts (list[QuestionAttemptModel]): Связь 1:N. Попытки ответа на вопрос.
    """

    __tablename__ = 'questions'

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    section_id: Mapped[str] = mapped_column(ForeignKey('sections.id', ondelete='CASCADE'))
    text: Mapped[str] = mapped_column(Text)
    position: Mapped[int] = mapped_column(Integer)
    question_type: Mapped[str] = mapped_column(String(50))
    max_attempts: Mapped[int] = mapped_column(Integer)
    reward_points: Mapped[int] = mapped_column(Integer)

    section = relationship('SectionModel', back_populates='questions')
    answer_options = relationship(
        'AnswerOptionModel',
        back_populates='question',
        cascade='all, delete-orphan',
        order_by='AnswerOptionModel.position',
    )
    attempts = relationship(
        'QuestionAttemptModel',
        back_populates='question',
        cascade='all, delete-orphan',
        order_by='QuestionAttemptModel.attempt_number',
    )
