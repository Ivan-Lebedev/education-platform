from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.entities.question import QuestionType


class QuestionWriteRequest(BaseModel):
    """Базовая схема данных тела запроса при записи данных вопроса."""

    text: str = Field(min_length=1)
    position: int = Field(ge=1)
    question_type: QuestionType
    max_attempts: int = Field(ge=1)
    reward_points: int = Field(ge=1)


class CreateQuestionRequest(QuestionWriteRequest):
    """Схема данных тела запроса при создании вопроса."""


class UpdateQuestionRequest(QuestionWriteRequest):
    """Схема данных тела запроса при обновлении вопроса."""


class QuestionResponse(BaseModel):
    """Схема данных тела ответа при получении вопроса."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    section_id: UUID
    text: str
    position: int
    question_type: QuestionType
    max_attempts: int
    reward_points: int
    answer_option_ids: list[UUID]


class AnswerOptionWriteRequest(BaseModel):
    """Базовая схема данных тела запроса при записи данных ответа на вопрос."""

    text: str = Field(min_length=1)
    position: int = Field(ge=1)
    is_correct: bool = False


class CreateAnswerOptionRequest(AnswerOptionWriteRequest):
    """Схема данных тела запроса при создании ответа на вопрос."""


class UpdateAnswerOptionRequest(AnswerOptionWriteRequest):
    """Схема данных тела запроса при обновлении ответа на вопрос."""


class AnswerOptionResponse(BaseModel):
    """Схема данных тела ответа при получении ответа на вопрос."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_id: UUID
    text: str
    position: int
    is_correct: bool
