from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.domain.entities import QuestionResultStatus, QuestionType


@dataclass(slots=True)
class QuestionAttemptAnswerOptionDTO:
    """
    Вариант ответа на вопрос, отображаемый студенту.

    Attributes:
        id (UUID): УИН экземпляра сущности 'Вариант ответа на вопрос'.
        text (str): Формулировка вопроса.
        position (int): Порядковый номер варианта ответа на вопрос внутри вопроса.
    """

    id: UUID
    text: str
    position: int


@dataclass(slots=True)
class StartQuestionAttemptDTO:
    """
    Описание состояния вопроса для текущего студента.

    Attributes:
        question_id (UUID): УИН сущности 'Вопрос'.
        text (str): Формулировка вопроса.
        question_type (QuestionType): Тип вопроса — одиночный или множественный выбор.
        attempt_number (int): Номер текущей, ещё не совершённой попытки (совершенные + 1).
        max_attempts (int): Количество разрешенных попыток ответа на вопрос.
        reward_points (int): Количество учебных баллов,
            получаемых студентом за верный ответ на вопрос.
        can_submit (bool): Можно ли отправить ответ: лимит не исчерпан и верной попытки ещё нет.
        is_solved (bool): Имеется ли уже верная попытка.
        attempts_used (int): Число уже совершённых попыток.
        selected_option_ids (list[UUID]): Варианты, выбранные в последней попытке,
            для предзаполнения формы. Пустой список, если попыток не было.
        last_result_status (QuestionResultStatus | None): Статус последней попытки или `None`,
            если попыток не было.
        last_awarded_points (int | None): Баллы за последнюю попытку или `None`,
            если попыток не было.
        answer_options (list[QuestionAttemptAnswerOptionDTO]): Варианты ответа,
            упорядоченные по `position`, без признаков правильности.
    """

    question_id: UUID
    text: str
    question_type: QuestionType
    attempt_number: int
    max_attempts: int
    reward_points: int
    can_submit: bool
    is_solved: bool
    attempts_used: int
    selected_option_ids: list[UUID] = field(default_factory=list[UUID])
    last_result_status: QuestionResultStatus | None = None
    last_awarded_points: int | None = None
    answer_options: list[QuestionAttemptAnswerOptionDTO] = field(
        default_factory=list[QuestionAttemptAnswerOptionDTO]
    )


@dataclass(slots=True)
class QuestionAttemptResultDTO:
    """
    Результат проверки совершённой попытки ответа на вопрос.

    Attributes:
        attempt_id (UUID): УИН сохранённой сущности 'Попытка ответа на вопрос'.
        question_id (UUID): УИН сущности 'Вопрос', на который отвечал студент.
        attempt_number (int): Порядковый номер попытки ответа на вопрос.
        result_status (QuestionResultStatus): Результат попытки — верный или неверный ответ.
        awarded_points (int): Начисленные баллы; `0` при неверном ответе.
        checked_at (datetime): Момент проверки попытки.
        selected_option_ids (list[UUID]): Варианты, выбранные студентом в попытке.
    """

    attempt_id: UUID
    question_id: UUID
    attempt_number: int
    result_status: QuestionResultStatus
    awarded_points: int
    checked_at: datetime
    selected_option_ids: list[UUID]
