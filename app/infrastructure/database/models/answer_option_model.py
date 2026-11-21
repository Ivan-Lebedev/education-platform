from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base


class AnswerOptionModel(Base):
    """
    SQLAlchemy-модель сущности 'Вариант ответа на вопрос'.

    Attributes:
        id (str): УИН экземпляра модели.
        question_id (str): УИН вопроса, которому принадлежит вариант ответа на вопрос.
        text (str): Содержимое варианта ответа на вопрос.
        position (int): Порядковый номер варианта ответа на вопрос внутри вопроса.
        is_correct (bool): Является ли данный вариант ответа на вопрос верным.

        question (QuestionModel): Связь N:1. Вопрос, которому принадлежит вариант ответа на вопрос.
    """

    __tablename__ = 'answer_options'

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question_id: Mapped[str] = mapped_column(ForeignKey('questions.id', ondelete='CASCADE'))
    text: Mapped[str] = mapped_column(Text)
    position: Mapped[int] = mapped_column(Integer)
    is_correct: Mapped[bool] = mapped_column(Boolean)

    question = relationship('QuestionModel', back_populates='answer_options')
