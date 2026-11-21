from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.models.base import Base


class UserModel(Base):
    """
    SQLAlchemy-модель сущности 'Пользователь'.

    Attributes:
        id (str): УИН экземпляра модели.
        email (str): Электронная почта пользователя.
        hashed_password (str): Хеш пароля пользователя.
        role (str): Роль пользователя.

        courses (list[CourseModel]): Связь 1:N. Курсы, в которых пользователь является автором.
    """

    __tablename__ = 'users'

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50))

    courses = relationship(
        'CourseModel',
        back_populates='author',
        cascade='all, delete-orphan',
    )
