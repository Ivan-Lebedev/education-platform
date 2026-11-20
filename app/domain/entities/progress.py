from dataclasses import dataclass, field
from uuid import UUID

from app.domain.exceptions import InvalidProgressError

from .module import Module
from .question_attempt import QuestionAttempt
from .section import Section


@dataclass(slots=True)
class Progress:
    """
    Доменная сущность 'Прогресс прохождения курса'.

    Списки завершённых вопросов и разделов не содержат дубликатов.

    Прогресс не синхронизируется при удалении контента курса: после удаления раздела или вопроса
    его УИН может остаться в списках. Поэтому количество отмеченных разделов способно превышать
    актуальное количество разделов курса. Расчётные методы приводят результат
    к допустимому диапазону самостоятельно.

    Attributes:
        id (UUID): УИН экземпляра сущности.
        student_id (UUID): УИН студента, которому принадлежит прогресс.
        course_id (UUID): УИН курса, которому принадлежит прогресс.
        completed_question_ids (list[UUID]): УИН решенных студентом вопросов.
        completed_section_ids (list[UUID]): УИН пройденных студентом разделов.
        completed_module_ids (list[UUID]): УИН пройденных студентом модулей.
        total_points (int): Общее количество заработанных баллов студентом.
    """

    id: UUID
    student_id: UUID
    course_id: UUID
    completed_question_ids: list[UUID] = field(default_factory=list[UUID])
    completed_section_ids: list[UUID] = field(default_factory=list[UUID])
    completed_module_ids: list[UUID] = field(default_factory=list[UUID])
    total_points: int = 0

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if len(self.completed_question_ids) != len(set(self.completed_question_ids)):
            raise InvalidProgressError('Progress cannot contain duplicate completed questions.')
        if len(self.completed_section_ids) != len(set(self.completed_section_ids)):
            raise InvalidProgressError('Progress cannot contain duplicate completed sections.')
        if len(self.completed_module_ids) != len(set(self.completed_module_ids)):
            raise InvalidProgressError('Progress cannot contain duplicate completed modules.')
        if self.total_points < 0:
            raise InvalidProgressError('Progress total points cannot be negative.')

    def has_completed_question(self, question_id: UUID) -> bool:
        """Решен ли указанный вопрос."""

        return question_id in self.completed_question_ids

    def has_completed_section(self, section_id: UUID) -> bool:
        """Завершен ли указанный раздел."""

        return section_id in self.completed_section_ids

    def has_completed_module(self, module_id: UUID) -> bool:
        """Завершен ли указанный модуль."""

        return module_id in self.completed_module_ids

    def mark_question_completed(self, question_id: UUID) -> None:
        """Помечает вопрос как решенный."""

        if question_id not in self.completed_question_ids:
            self.completed_question_ids.append(question_id)

    def mark_section_completed(self, section_id: UUID) -> None:
        """Помечает раздел как завершенный."""

        if section_id not in self.completed_section_ids:
            self.completed_section_ids.append(section_id)

    def mark_module_completed(self, module_id: UUID) -> None:
        """Помечает модуль как завершенный."""

        if module_id not in self.completed_module_ids:
            self.completed_module_ids.append(module_id)

    def apply_correct_attempt(self, attempt: QuestionAttempt) -> bool:
        """
        Обновляет прогресс после попытки решения вопроса.

        Отмечает вопрос решенным, если попытка по вопросу завершилась правильно.
        Добавляет учебные баллы в прогресс при первом решении.

        Предполагается, что вопрос, по которому совершена попытка, относится к курсу этого
        прогресса. Попытка хранит только УИН вопроса, а принадлежность вопроса к курсу определяется
        через раздел и модуль — эти данные сущности попытки недоступны,
        поэтому проверка выполняется в сценарии.

        Args:
            attempt (QuestionAttempt): Попытка ответа на вопрос.

        Returns:
            bool: `True`, если вопрос отмечен решённым впервые;
                `False`, если попытка неверна или вопрос уже был отмечен решённым.

        Raises:
            InvalidProgressError: Если попытка принадлежит другому студенту.
        """

        if attempt.student_id != self.student_id:
            raise InvalidProgressError('Question attempt does not belong to this student.')

        if not attempt.is_correct():
            return False

        already_completed = self.has_completed_question(attempt.question_id)
        if already_completed:
            return False

        self.mark_question_completed(attempt.question_id)
        self.add_points(attempt.awarded_points)  # type: ignore Завершенная попытка не может иметь полей со значением None.
        return True

    def sync_section_completion(self, section: Section) -> bool:
        """
        Отмечает раздел завершённым, если все его вопросы решены.

        Предполагается, что раздел относится к курсу этого прогресса.
        Проверка принадлежности выполняется в сценарии.

        Args:
            section (Section): Раздел, завершение которого проверяется.

        Returns:
            bool: `True`, если раздел отмечен завершённым впервые;
                `False`, если не все вопросы раздела решены или раздел уже был отмечен.
        """

        if not section.is_completed_by(self.completed_question_ids):
            return False

        already_completed = self.has_completed_section(section.id)
        self.mark_section_completed(section.id)
        return not already_completed

    def completed_sections_count(self) -> int:
        """Возвращает количество завершенных разделов."""

        return len(self.completed_section_ids)

    def sync_module_completion(self, module: Module) -> bool:
        """
        Отмечает модуль завершённым, если все его разделы завершены.

        Предполагается, что модуль относится к курсу этого прогресса.
        Проверка принадлежности выполняется в сценарии.

        Args:
            module (Module): Модуль, завершение которого проверяется.

        Returns:
            bool: `True`, если модуль отмечен завершённым впервые;
                `False`, если не все разделы завершены или модуль уже был отмечен.
        """

        if not module.is_completed_by(self.completed_section_ids):
            return False

        already_completed = self.has_completed_module(module.id)
        self.mark_module_completed(module.id)
        return not already_completed

    def completed_modules_count(self) -> int:
        """Возвращает количество завершенных модулей."""

        return len(self.completed_module_ids)

    def course_completion_ratio(self, total_sections_count: int) -> float:
        """
        Возвращает долю завершённых разделов курса.

        Args:
            total_sections_count (int): Число актуальных разделов в курсе.

        Returns:
            float: Значение от `0.0` до `1.0`. При числе актуальных разделов < 1 возвращает `0.0`.
                Если завершенных разделов больше чем актуальных — результат ограничивается '1.0'.

        Note:
            Ограничение сверху скрывает рассогласование данных, а не устраняет его.
            Причина рассогласования описана в документации класса.
        """

        if total_sections_count < 1:
            return 0.0
        return min(1.0, len(self.completed_section_ids) / total_sections_count)

    def is_course_completed(self, total_sections_count: int) -> bool:
        """
        Проверяет, завершено ли прохождение курса.

        Args:
            total_sections_count (int): Общее число разделов в курсе.

        Returns:
            bool: `True`, если завершённых разделов не меньше общего числа и курс содержит хотя бы
                один раздел, иначе `False`. Курс без разделов завершённым не считается.
        """

        return total_sections_count > 0 and len(self.completed_section_ids) >= total_sections_count

    def add_points(self, points: int) -> None:
        """
        Добавляет учебные баллы к текущему прогрессу.

        Args:
            points (int): Количество добавляемых учебных баллов.

        Raises:
            InvalidProgressError: Если было передано отрицательное количество баллов к зачислению.
        """

        if points < 0:
            raise InvalidProgressError('Progress points increment cannot be negative.')
        self.total_points += points

    def has_any_points(self) -> bool:
        """Заработал ли студент учебные баллы за прохождение курса."""

        return self.total_points > 0

    def is_empty(self) -> bool:
        """Имеется ли прогресс выполнения курса."""

        return (
            not self.completed_question_ids
            and not self.completed_section_ids
            and not self.completed_module_ids
            and self.total_points == 0
        )
