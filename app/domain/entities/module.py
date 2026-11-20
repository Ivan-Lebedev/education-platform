from dataclasses import dataclass, field
from typing import Collection
from uuid import UUID

from app.domain.exceptions import InvalidModuleError


@dataclass(slots=True)
class Module:
    """
    Доменная сущность 'Модуль' — крупный блок внутри сущности 'Курс' для его разбиения на понятные
    части, с которыми потом смогут работать интерфейс, сценарии взаимодействия и логика прогресса.
    """

    id: UUID
    course_id: UUID
    title: str
    description: str
    position: int
    section_ids: list[UUID] = field(default_factory=list[UUID])

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if not self.title or not self.title.strip():
            raise InvalidModuleError('Module title cannot be empty.')
        if not self.description or not self.description.strip():
            raise InvalidModuleError('Module description cannot be empty.')
        if self.position < 1:
            raise InvalidModuleError('Module position must be positive.')

    def update(self, title: str, description: str, position: int) -> None:
        self.title = title
        self.description = description
        self.position = position
        self._validate()

    def add_section(self, section_id: UUID) -> None:
        if section_id not in self.section_ids:
            self.section_ids.append(section_id)

    def remove_section(self, section_id: UUID) -> None:
        if section_id in self.section_ids:
            self.section_ids.remove(section_id)

    def can_be_completed(self) -> bool:
        """Имеются ли у модуля разделы, по которым его можно завершить."""

        return bool(self.section_ids)

    def is_completed_by(self, completed_section_ids: Collection[UUID]) -> bool:
        """
        Завершен ли модуль.

        Args:
            completed_section_ids (Collection[UUID]): Набор УИН завершенных разделов.

        Returns:
            bool: 'True', если у модуля имеются разделы и каждый из них завершен, иначе — 'False'.
        """

        if not self.can_be_completed():
            return False
        return all(section_id in completed_section_ids for section_id in self.section_ids)
