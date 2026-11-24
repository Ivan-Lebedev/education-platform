from app.presentation.api.schemas.questions import (
    AnswerOptionResponse,
    CreateAnswerOptionRequest,
    CreateQuestionRequest,
    QuestionResponse,
    UpdateAnswerOptionRequest,
    UpdateQuestionRequest,
)

from .auth import (
    CurrentUserResponse,
    LoginRequest,
    RegisteredUserResponse,
    RegisterUserRequest,
    TokenResponse,
)
from .content import (
    CourseListItemResponse,
    CourseResponse,
    CourseStructureResponse,
    LectureResponse,
    LectureStructureResponse,
    ModuleStructureResponse,
    SectionStructureResponse,
)
from .courses import CreateCourseRequest, UpdateCourseRequest
from .errors import ErrorResponse
from .lectures import CreateLectureRequest, UpdateLectureRequest
from .modules import (
    CreateModuleRequest,
    ModuleResponse,
    UpdateModuleRequest,
)
from .question_attempts import (
    QuestionAttemptResultResponse,
    StartQuestionAttemptResponse,
    SubmitQuestionAnswerRequest,
)
from .sections import (
    CreateSectionRequest,
    SectionResponse,
    UpdateSectionRequest,
)

__all__ = [
    'CreateQuestionRequest',
    'UpdateQuestionRequest',
    'QuestionResponse',
    'CreateAnswerOptionRequest',
    'UpdateAnswerOptionRequest',
    'AnswerOptionResponse',
    'CurrentUserResponse',
    'LoginRequest',
    'RegisteredUserResponse',
    'RegisterUserRequest',
    'TokenResponse',
    'CourseListItemResponse',
    'CourseResponse',
    'CourseStructureResponse',
    'LectureResponse',
    'LectureStructureResponse',
    'ModuleStructureResponse',
    'SectionStructureResponse',
    'CreateCourseRequest',
    'UpdateCourseRequest',
    'CreateModuleRequest',
    'UpdateModuleRequest',
    'ModuleResponse',
    'StartQuestionAttemptResponse',
    'SubmitQuestionAnswerRequest',
    'QuestionAttemptResultResponse',
    'CreateSectionRequest',
    'UpdateSectionRequest',
    'SectionResponse',
    'CreateLectureRequest',
    'UpdateLectureRequest',
    'ErrorResponse',
]
