from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.entities import QuestionAttempt


class QuestionAttemptRepository(ABC):
    "Контракт репозитория для сущности 'Попытка ответа на вопрос'."

    @abstractmethod
    async def get_by_id(self, attempt_id: UUID) -> QuestionAttempt | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_student_and_question(
        self,
        student_id: UUID,
        question_id: UUID,
    ) -> list[QuestionAttempt]:
        """
        Возвращает историю попыток ответа студента на указанный вопрос.

        Args:
            student_id (UUID): УИН пользователя, чья история попыток извлекается.
            question_id (UUID): УИН вопроса, по которому извлекается история.

        Returns:
            list[QuestionAttempt]: Список попыток, упорядоченных по возрастанию `attempt_number`.
                Пустой список, если попыток нет.
        """

        raise NotImplementedError

    @abstractmethod
    async def exists_by_question_id(self, question_id: UUID) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def add(self, attempt: QuestionAttempt) -> None:
        raise NotImplementedError
