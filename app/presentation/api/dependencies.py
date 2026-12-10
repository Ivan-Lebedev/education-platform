from collections.abc import AsyncIterator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.interfaces.services import PasswordHasher
from app.application.interfaces.services.token_service import TokenService
from app.application.use_cases import (
    CreateAnswerOptionUseCase,
    CreateCourseUseCase,
    CreateLectureUseCase,
    CreateModuleUseCase,
    CreateQuestionUseCase,
    CreateSectionUseCase,
    DeleteCourseUseCase,
    DeleteLectureUseCase,
    DeleteModuleUseCase,
    DeleteSectionUseCase,
    GetCourseStructureUseCase,
    GetCoursesUseCase,
    GetCourseUseCase,
    GetLectureUseCase,
    GetQuestionAttemptResultUseCase,
    LoginUserUseCase,
    RegisterUserUseCase,
    StartQuestionAttemptUseCase,
    SubmitQuestionAnswerUseCase,
    UpdateAnswerOptionUseCase,
    UpdateCourseUseCase,
    UpdateLectureUseCase,
    UpdateModuleUseCase,
    UpdateQuestionUseCase,
    UpdateSectionUseCase,
)
from app.application.use_cases.answer_options.delete_answer_option import DeleteAnswerOptionUseCase
from app.application.use_cases.questions.delete_question import DeleteQuestionUseCase
from app.domain.entities import User
from app.infrastructure.database import SessionFactory, SqlAlchemyUnitOfWork
from app.infrastructure.security.jwt_token_service import InvalidTokenError, JwtTokenService
from app.infrastructure.security.password_hasher import PwdlibPasswordHasher
from app.presentation.exceptions import AuthenticationError, PermissionDeniedError


async def get_uow() -> AsyncIterator[SqlAlchemyUnitOfWork]:
    """
    Асинхронный генератор, создающий объект 'SqlAlchemyUnitOfWork' с фабрикой сессий.

    Используется как вспомогательная зависимость для зависимостей получения
    сценариев взаимодействия при обработке маршрутов через Depends (DI).
    """

    async with SqlAlchemyUnitOfWork(session_factory=SessionFactory) as uow:
        yield uow


def get_get_courses_use_case(uow: SqlAlchemyUnitOfWork = Depends(get_uow)) -> GetCoursesUseCase:
    "Провайдер зависимости, возвращающий сценарий получения списка курсов."

    return GetCoursesUseCase(course_repository=uow.courses)


def get_get_course_use_case(uow: SqlAlchemyUnitOfWork = Depends(get_uow)) -> GetCourseUseCase:
    "Провайдер зависимости, возвращающий сценарий получения курса."

    return GetCourseUseCase(course_repository=uow.courses)


def get_get_course_structure_use_case(
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
) -> GetCourseStructureUseCase:
    "Провайдер зависимости, возвращающий сценарий получения полной структуры курса."

    return GetCourseStructureUseCase(
        course_repository=uow.courses,
        module_repository=uow.modules,
        section_repository=uow.sections,
        lecture_repository=uow.lectures,
    )


def get_get_lecture_use_case(uow: SqlAlchemyUnitOfWork = Depends(get_uow)) -> GetLectureUseCase:
    "Провайдер зависимости, возвращающий сценарий получения лекции из раздела модуля курса."

    return GetLectureUseCase(lecture_repository=uow.lectures)


def get_create_course_use_case() -> CreateCourseUseCase:
    "Провайдер зависимости, возвращающий сценарий создания курса."

    return CreateCourseUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_course_use_case() -> UpdateCourseUseCase:
    "Провайдер зависимости, возвращающий сценарий обновления курса."

    return UpdateCourseUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_course_use_case() -> DeleteCourseUseCase:
    "Провайдер зависимости, возвращающий сценарий удаления курса."

    return DeleteCourseUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_create_module_use_case() -> CreateModuleUseCase:
    "Провайдер зависимости, возвращающий сценарий создания модуля курса."

    return CreateModuleUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_module_use_case() -> UpdateModuleUseCase:
    "Провайдер зависимости, возвращающий сценарий обновления модуля курса."

    return UpdateModuleUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_module_use_case() -> DeleteModuleUseCase:
    "Провайдер зависимости, возвращающий сценарий удаления модуля из курса."

    return DeleteModuleUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_create_section_use_case() -> CreateSectionUseCase:
    "Провайдер зависимости, возвращающий сценарий создания раздела из модуля курса."

    return CreateSectionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_section_use_case() -> UpdateSectionUseCase:
    "Провайдер зависимости, возвращающий сценарий обновления раздела из модуля курса."

    return UpdateSectionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_section_use_case() -> DeleteSectionUseCase:
    "Провайдер зависимости, возвращающий сценарий удаления раздела из модуля курса."

    return DeleteSectionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_create_lecture_use_case() -> CreateLectureUseCase:
    "Провайдер зависимости, возвращающий сценарий создания лекции из раздела модуля курса."

    return CreateLectureUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_lecture_use_case() -> DeleteLectureUseCase:
    "Провайдер зависимости, возвращающий сценарий удаления лекции из раздела модуля курса."

    return DeleteLectureUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_lecture_use_case() -> UpdateLectureUseCase:
    "Провайдер зависимости, возвращающий сценарий обновления лекции из раздела модуля курса."

    return UpdateLectureUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_password_hasher() -> PasswordHasher:
    "Провайдер зависимости, возвращающий сервис по работе с хешами паролей."

    return PwdlibPasswordHasher()


def get_token_service() -> TokenService:
    "Провайдер зависимости, возвращающий сервис по работе с JWT."

    return JwtTokenService()


def get_register_user_use_case() -> RegisterUserUseCase:
    "Провайдер зависимости, возвращающий сценарий регистрации пользователя."

    return RegisterUserUseCase(
        uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory),
        password_hasher=get_password_hasher(),
    )


def get_login_user_use_case() -> LoginUserUseCase:
    "Провайдер зависимости, возвращающий сценарий логина пользователя."

    return LoginUserUseCase(
        uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory),
        password_hasher=get_password_hasher(),
        token_service=get_token_service(),
    )


# auto_error=False т.к. необходимо явно контролировать, какую ошибку и в каком формате вернет API,
# при отсутствии или повреждении токена. Если оставить стандартное автоматическое поведение,
# часть auth-ошибок начнет обходить пользовательскую схему ErrorResponse и обработчики исключений.
http_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(http_bearer),
    uow: SqlAlchemyUnitOfWork = Depends(get_uow),
    token_service: TokenService = Depends(get_token_service),
) -> User:
    """
    Провайдер зависимости для получения аутентифицированного пользователя из JWT-токена.

    Используется в защищённых маршрутах для проверки аутентификации пользователя,
    отправившего запрос.

    Извлекает Bearer-токен из заголовка запроса, валидирует его через сервис токенов,
    извлекает идентификатор пользователя и загружает экземпляр пользователя из БД.
    После загрузки пользователя транзакция чтения завершается через rollback(),
    чтобы сразу вернуть соединение в пул.

    Args:
        credentials (HTTPAuthorizationCredentials | None): Учётные данные из заголовка
            Authorization. Извлекаются через HTTPBearer. Могут отсутствовать, если
            заголовок не передан.
        uow (SqlAlchemyUnitOfWork): Unit of Work для доступа к репозиториям.
        token_service (TokenService): Сервис для валидации и декодирования JWT-токенов.

    Returns:
        User: Экземпляр аутентифицированного пользователя.

    Raises:
        AuthenticationError: Если учётные данные отсутствуют, схема аутентификации
            не является Bearer, токен невалиден или истёк, либо пользователь
            с идентификатором из токена не найден в БД.
    """

    if credentials is None:
        raise AuthenticationError('Authentication credentials were not provided.')

    if credentials.scheme.lower() != 'bearer':
        raise AuthenticationError('Authentication scheme must be Bearer.')

    try:
        user_id = token_service.get_user_id(credentials.credentials)
    except InvalidTokenError as exc:
        raise AuthenticationError(str(exc)) from exc

    user = await uow.users.get_by_id(user_id)
    await uow.rollback()
    if user is None:
        raise AuthenticationError('User from token was not found.')

    return user


async def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Провайдер зависимости для получения аутентифицированного
    пользователя-администратора из JWT-токена.

    Расширяет провайдер `get_current_user`, добавляя проверку прав администратора.
    Используется в защищённых маршрутах, доступных только администраторам.

    Сначала выполняется аутентификация через `get_current_user` (извлечение и валидация
    JWT-токена, извлечение пользователя, отправившего запрос, из БД),
    затем проверяется наличие прав администратора у пользователя.

    Args:
        current_user (User): Аутентифицированный пользователь, полученный через
            провайдер `get_current_user`.

    Returns:
        User: Экземпляр аутентифицированного пользователя с правами администратора.

    Raises:
        AuthenticationError: Если учётные данные отсутствуют, токен невалиден
            или пользователь не найден (наследуется от `get_current_user`).
        PermissionDeniedError: Если пользователь аутентифицирован, но не имеет
            прав администратора.
    """

    if not current_user.can_manage_platform():
        raise PermissionDeniedError('Admin access is required.')
    return current_user


async def get_current_author_or_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Провайдер зависимости для получения аутентифицированного пользователя из JWT-токена.

    Расширяет провайдер `get_current_user`, добавляя проверку прав управления учебным контентом.
    Используется в защищённых маршрутах для проверки прав администратора
    или авторства пользователя, отправившего запрос.

    Сначала выполняется аутентификация через `get_current_user` (извлечение и валидация
    JWT-токена, извлечение пользователя, отправившего запрос, из БД),
    затем проверяется право управления учебным контентом у пользователя.

    Args:
        current_user (User): Аутентифицированный пользователь, полученный через
            провайдер `get_current_user`.

    Returns:
        User: Экземпляр аутентифицированного пользователя с правами управления учебным контентом.

    Raises:
        AuthenticationError: Если учётные данные отсутствуют, токен невалиден
            или пользователь не найден (наследуется от `get_current_user`).
        PermissionDeniedError: Если пользователь аутентифицирован, но не имеет
            прав управления контентом.
    """

    if not current_user.can_manage_content():
        raise PermissionDeniedError('Author or admin access is required.')
    return current_user


def get_create_question_use_case() -> CreateQuestionUseCase:
    """Провайдер зависимости, возвращающий сценарий создания вопроса из раздела модуля курса."""

    return CreateQuestionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_question_use_case() -> UpdateQuestionUseCase:
    """Провайдер зависимости, возвращающий сценарий обновления вопроса из раздела модуля курса."""

    return UpdateQuestionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_question_use_case() -> DeleteQuestionUseCase:
    """Провайдер зависимости, возвращающий сценарий удаления вопроса из раздела модуля курса."""

    return DeleteQuestionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_create_answer_option_use_case() -> CreateAnswerOptionUseCase:
    """Провайдер зависимости, возвращающий сценарий создания ответа на вопрос."""

    return CreateAnswerOptionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_update_answer_option_use_case() -> UpdateAnswerOptionUseCase:
    """Провайдер зависимости, возвращающий сценарий обновления ответа на вопрос."""

    return UpdateAnswerOptionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_delete_answer_option_use_case() -> DeleteAnswerOptionUseCase:
    """Провайдер зависимости, возвращающий сценарий удаления ответа на вопрос."""

    return DeleteAnswerOptionUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_start_question_attempt_use_case() -> StartQuestionAttemptUseCase:
    """Провайдер зависимости, возвращающий сценарий намеренья создать попытку ответа на вопрос."""

    return StartQuestionAttemptUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_submit_question_answer_use_case() -> SubmitQuestionAnswerUseCase:
    """Провайдер зависимости, возвращающий сценарий создания попытки ответа на вопрос."""

    return SubmitQuestionAnswerUseCase(uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory))


def get_get_question_attempt_result_use_case() -> GetQuestionAttemptResultUseCase:
    """
    Провайдер зависимости, возвращающий сценарий получения результата попытки ответа на вопрос.
    """

    return GetQuestionAttemptResultUseCase(
        uow=SqlAlchemyUnitOfWork(session_factory=SessionFactory)
    )
