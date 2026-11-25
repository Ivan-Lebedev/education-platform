from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.application.exceptions import (
    AnswerOptionNotFoundError,
    ApplicationError,
    CourseNotFoundError,
    LectureNotFoundError,
    ModuleNotFoundError,
    PermissionDeniedError as ApplicationPermissionDeniedError,
    QuestionAttemptNotFoundError,
    QuestionNotFoundError,
    SectionNotFoundError,
)
from app.domain.exceptions import DomainError
from app.presentation.api.schemas import ErrorResponse
from app.presentation.exceptions import (
    AuthenticationError,
    PermissionDeniedError as PresentationPermissionDeniedError,
)


def build_error_response(error: str, message: str, status_code: int) -> JSONResponse:
    """
    Формирует JSON-ответ об ошибке в формате `ErrorResponse`.

    Сообщение передаётся клиенту без фильтрации: предполагается,
    что тексты исключений предназначены для внешнего чтения.

    Args:
        error (str): Машиночитаемый код ошибки, например 'course_not_found'.
        message (str): Человекочитаемое описание для клиента, например 'Course not found.'.
        status_code (int): HTTP-статус ответа.

    Returns:
        JSONResponse: Ответ с телом `{'error': ..., 'message': ...}`.
    """

    payload = ErrorResponse(error=error, message=message)
    return JSONResponse(status_code=status_code, content=payload.model_dump())


async def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Возвращает 400 `domain_error` для `DomainError`.

    Применяется ко всем подклассам `DomainError`, для которых не зарегистрирован
    отдельный обработчик.
    """

    return build_error_response(
        error='domain_error',
        message=str(exc),
        status_code=status.HTTP_400_BAD_REQUEST,
    )


async def application_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Возвращает 400 `application_error` для `ApplicationError`.

    Применяется ко всем подклассам `ApplicationError`, для которых не зарегистрирован
    отдельный обработчик.
    """

    return build_error_response(
        error='application_error',
        message=str(exc),
        status_code=status.HTTP_400_BAD_REQUEST,
    )


async def course_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 404 `course_not_found` для `CourseNotFoundError`."""

    return build_error_response(
        error='course_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def module_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 404 `module_not_found` для `ModuleNotFoundError`."""

    return build_error_response(
        error='module_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def section_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 404 `section_not_found` для `SectionNotFoundError`."""

    return build_error_response(
        error='section_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def lecture_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 404 `lecture_not_found` для `LectureNotFoundError`."""

    return build_error_response(
        error='lecture_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def authentication_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 401 `authentication_error` для `AuthenticationError`."""

    return build_error_response(
        error='authentication_error',
        message=str(exc),
        status_code=status.HTTP_401_UNAUTHORIZED,
    )


async def application_permission_denied_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Возвращает 403 `permission_denied` для `PermissionDeniedError` из прикладного слоя."""

    return build_error_response(
        error='permission_denied',
        message=str(exc),
        status_code=status.HTTP_403_FORBIDDEN,
    )


async def presentation_permission_denied_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Возвращает 403 `permission_denied` для `PermissionDeniedError` из презентационного слоя."""

    return build_error_response(
        error='permission_denied',
        message=str(exc),
        status_code=status.HTTP_403_FORBIDDEN,
    )


async def question_not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """Возвращает 404 `question_not_found` для `QuestionNotFoundError`."""

    return build_error_response(
        error='question_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def answer_option_not_found_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Возвращает 404 `answer_option_not_found` для `AnswerOptionNotFoundError`."""

    return build_error_response(
        error='answer_option_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def question_attempt_not_found_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Возвращает 404 `question_attempt_not_found` для `QuestionAttemptNotFoundError`."""

    return build_error_response(
        error='question_attempt_not_found',
        message=str(exc),
        status_code=status.HTTP_404_NOT_FOUND,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Сопоставляет ожидаемые ошибки с их обработчиками и регистрирует их в приложении.

    Args:
        app (FastAPI): Приложение, в котором регистрируются обработчики.
    """

    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_exception_handler(ApplicationError, application_error_handler)
    app.add_exception_handler(AuthenticationError, authentication_error_handler)
    app.add_exception_handler(
        ApplicationPermissionDeniedError,
        application_permission_denied_handler,
    )
    app.add_exception_handler(
        PresentationPermissionDeniedError,
        presentation_permission_denied_handler,
    )
    app.add_exception_handler(CourseNotFoundError, course_not_found_handler)
    app.add_exception_handler(ModuleNotFoundError, module_not_found_handler)
    app.add_exception_handler(SectionNotFoundError, section_not_found_handler)
    app.add_exception_handler(LectureNotFoundError, lecture_not_found_handler)
    app.add_exception_handler(QuestionNotFoundError, question_not_found_handler)
    app.add_exception_handler(AnswerOptionNotFoundError, answer_option_not_found_handler)
    app.add_exception_handler(QuestionAttemptNotFoundError, question_attempt_not_found_handler)
