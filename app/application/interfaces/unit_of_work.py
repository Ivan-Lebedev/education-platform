from abc import ABC, abstractmethod
from types import TracebackType

from .repositories import (
    AnswerOptionRepository,
    CourseRepository,
    LectureRepository,
    ModuleRepository,
    ProgressRepository,
    QuestionAttemptRepository,
    QuestionRepository,
    SectionRepository,
    UserRepository,
)


class UnitOfWork(ABC):
    """
    Контракт для объекта 'UnitOfWork'.

    Используется сценариями записи для управления транзакционной границей.

    Сценарии чтения используют репозитории напрямую, получая их как атрибуты объекта 'UnitOfWork',
    т.к. им не нужен транзакционный контроль и координация изменений.
    """

    courses: CourseRepository
    modules: ModuleRepository
    sections: SectionRepository
    lectures: LectureRepository
    questions: QuestionRepository
    question_attempts: QuestionAttemptRepository
    answer_options: AnswerOptionRepository
    progress: ProgressRepository
    users: UserRepository

    @abstractmethod
    async def __aenter__(self) -> 'UnitOfWork':
        raise NotImplementedError

    @abstractmethod
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def rollback(self) -> None:
        raise NotImplementedError
