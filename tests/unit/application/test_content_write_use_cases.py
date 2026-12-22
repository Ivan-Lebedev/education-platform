from uuid import UUID, uuid4

import pytest

from app.application.exceptions import (
    AnswerOptionNotFoundError,
    CourseNotFoundError,
    LectureNotFoundError,
    ModuleNotFoundError,
    QuestionAlreadyUsedError,
    QuestionNotFoundError,
    SectionNotFoundError,
)
from app.application.use_cases import (
    CreateAnswerOptionCommand,
    CreateAnswerOptionUseCase,
    CreateCourseCommand,
    CreateCourseUseCase,
    CreateLectureCommand,
    CreateLectureUseCase,
    CreateModuleCommand,
    CreateModuleUseCase,
    CreateQuestionCommand,
    CreateQuestionUseCase,
    CreateSectionCommand,
    CreateSectionUseCase,
    DeleteAnswerOptionCommand,
    DeleteAnswerOptionUseCase,
    DeleteCourseCommand,
    DeleteCourseUseCase,
    DeleteLectureCommand,
    DeleteLectureUseCase,
    DeleteModuleCommand,
    DeleteModuleUseCase,
    DeleteQuestionCommand,
    DeleteQuestionUseCase,
    DeleteSectionCommand,
    DeleteSectionUseCase,
    UpdateAnswerOptionCommand,
    UpdateAnswerOptionUseCase,
    UpdateCourseCommand,
    UpdateCourseUseCase,
    UpdateLectureCommand,
    UpdateLectureUseCase,
    UpdateModuleCommand,
    UpdateModuleUseCase,
    UpdateQuestionCommand,
    UpdateQuestionUseCase,
    UpdateSectionCommand,
    UpdateSectionUseCase,
)
from app.domain.entities import (
    AnswerOption,
    Course,
    Lecture,
    Module,
    Question,
    QuestionAttempt,
    QuestionType,
    Section,
    User,
    UserRole,
)
from app.domain.exceptions import InvalidQuestionError


def make_author() -> User:
    return User(
        id=uuid4(),
        email='author@example.com',
        hashed_password='hashed-password',
        role=UserRole.AUTHOR,
    )


def make_student() -> User:
    return User(
        id=uuid4(),
        email='student@example.com',
        hashed_password='hashed-password',
        role=UserRole.STUDENT,
    )


def make_owned_course(author: User) -> Course:
    return Course(
        id=uuid4(),
        author_id=author.id,
        title='Course',
        description='Description',
    )


def make_owned_module(course: Course) -> Module:
    module = Module(
        id=uuid4(),
        course_id=course.id,
        title='MVP stage',
        description='Content, users and access.',
        position=1,
    )
    course.add_module(module.id)
    return module


def make_owned_section(module: Module) -> Section:
    section = Section(
        id=uuid4(),
        module_id=module.id,
        title='Section 1',
        description='',
        position=1,
    )
    module.add_section(section.id)
    return section


def make_owned_lecture(section: Section) -> Lecture:
    lecture = Lecture(
        id=uuid4(),
        section_id=section.id,
        title='Lecture 1',
        content='Full lecture content',
        position=1,
    )
    section.add_lecture(lecture.id)
    return lecture


def make_owned_question(
    section: Section, question_type: QuestionType = QuestionType.SINGLE_CHOICE
) -> Question:
    question = Question(
        id=uuid4(),
        section_id=section.id,
        text='Question 1',
        position=1,
        question_type=question_type,
    )
    section.add_question(question.id)
    return question


def make_owned_answer_option(question: Question, is_correct: bool = False) -> AnswerOption:
    answer_option = AnswerOption(
        id=uuid4(),
        question_id=question.id,
        text='Answer option 1',
        position=1,
        is_correct=is_correct,
    )
    question.add_answer_option(answer_option.id)
    return answer_option


def make_question_attempt(question_id, student_id, selected_option_ids, attempt_number=1):
    return QuestionAttempt(
        id=uuid4(),
        question_id=question_id,
        student_id=student_id,
        attempt_number=attempt_number,
        selected_option_ids=selected_option_ids,
    )


class FakeCourseRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, Course] = {}

    async def get_by_id(self, course_id: UUID):
        return self.items.get(course_id)

    async def list(self):
        return list(self.items.values())

    async def add(self, course: Course) -> None:
        self.items[course.id] = course

    async def update(self, course: Course) -> None:
        self.items[course.id] = course

    async def remove(self, course_id: UUID) -> None:
        del self.items[course_id]


class FakeModuleRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, Module] = {}

    async def get_by_id(self, module_id: UUID):
        return self.items.get(module_id)

    async def get_by_ids(self, module_ids: list[UUID]):
        return [self.items[module_id] for module_id in module_ids if module_id in self.items]

    async def add(self, module: Module) -> None:
        self.items[module.id] = module

    async def update(self, module: Module) -> None:
        self.items[module.id] = module

    async def remove(self, module_id: UUID) -> None:
        del self.items[module_id]


class FakeSectionRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, Section] = {}

    async def get_by_id(self, section_id: UUID):
        return self.items.get(section_id)

    async def get_by_ids(self, section_ids: list[UUID]):
        return [self.items[section_id] for section_id in section_ids if section_id in self.items]

    async def add(self, section: Section) -> None:
        self.items[section.id] = section

    async def update(self, section: Section) -> None:
        self.items[section.id] = section

    async def remove(self, section_id: UUID) -> None:
        del self.items[section_id]


class FakeLectureRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, Lecture] = {}

    async def get_by_id(self, lecture_id: UUID):
        return self.items.get(lecture_id)

    async def get_by_ids(self, lecture_ids: list[UUID]):
        return [self.items[lecture_id] for lecture_id in lecture_ids if lecture_id in self.items]

    async def add(self, lecture: Lecture) -> None:
        self.items[lecture.id] = lecture

    async def update(self, lecture: Lecture) -> None:
        self.items[lecture.id] = lecture

    async def remove(self, lecture_id: UUID) -> None:
        del self.items[lecture_id]


class FakeQuestionRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, Question] = {}

    async def get_by_id(self, question_id: UUID):
        return self.items.get(question_id)

    async def get_by_ids(self, question_ids: list[UUID]):
        return [
            self.items[question_id] for question_id in question_ids if question_id in self.items
        ]

    async def add(self, question: Question) -> None:
        self.items[question.id] = question

    async def update(self, question: Question) -> None:
        self.items[question.id] = question

    async def remove(self, question_id: UUID) -> None:
        del self.items[question_id]


class FakeAnswerOptionRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, AnswerOption] = {}

    async def get_by_id(self, answer_option_id: UUID):
        return self.items.get(answer_option_id)

    async def get_by_ids(self, answer_option_ids: list[UUID]):
        return [
            self.items[answer_option_id]
            for answer_option_id in answer_option_ids
            if answer_option_id in self.items
        ]

    async def add(self, answer_option: AnswerOption) -> None:
        self.items[answer_option.id] = answer_option

    async def update(self, answer_option: AnswerOption) -> None:
        self.items[answer_option.id] = answer_option

    async def remove(self, answer_option_id: UUID) -> None:
        del self.items[answer_option_id]


class FakeQuestionAttemptRepository:
    def __init__(self) -> None:
        self.items: dict[UUID, QuestionAttempt] = {}

    async def get_by_id(self, attempt_id: UUID):
        return self.items.get(attempt_id)

    async def get_by_student_and_question(self, student_id: UUID, question_id: UUID):
        attempts = [
            item
            for item in self.items.values()
            if item.student_id == student_id and item.question_id == question_id
        ]
        return sorted(attempts, key=lambda item: item.attempt_number)

    async def add(self, attempt: QuestionAttempt) -> None:
        self.items[attempt.id] = attempt

    async def exists_by_question_id(self, question_id: UUID):
        for question_attempt in self.items.values():
            if question_attempt.question_id == question_id:
                return True
        return False


class FakeUnitOfWork:
    def __init__(self) -> None:
        self.courses = FakeCourseRepository()
        self.modules = FakeModuleRepository()
        self.sections = FakeSectionRepository()
        self.lectures = FakeLectureRepository()
        self.questions = FakeQuestionRepository()
        self.answer_options = FakeAnswerOptionRepository()
        self.question_attempts = FakeQuestionAttemptRepository()
        self.users = None
        self.committed = False
        self.rolled_back = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            await self.rollback()

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True


async def test_create_course_adds_course_and_commits() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    use_case = CreateCourseUseCase(uow=uow)

    result = await use_case.execute(
        CreateCourseCommand(
            actor=actor,
            title='FastAPI course',
            description='Clean architecture in practice.',
        )
    )

    assert result.id in uow.courses.items
    assert result.author_id == actor.id
    assert uow.committed is True


async def test_update_course_changes_existing_course() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)

    use_case = UpdateCourseUseCase(uow=uow)
    result = await use_case.execute(
        UpdateCourseCommand(
            actor=actor,
            course_id=course.id,
            title='New',
            description='New description',
        )
    )

    assert result.title == 'New'
    assert result.description == 'New description'
    assert uow.committed is True


async def test_update_course_raises_not_found_when_course_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateCourseUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(CourseNotFoundError):
        await use_case.execute(
            UpdateCourseCommand(
                actor=actor,
                course_id=uuid4(),
                title='New',
                description='New description',
            )
        )


async def test_delete_course_existing_course() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteCourseUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    lecture = make_owned_lecture(section)
    await uow.lectures.add(lecture)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option)

    await use_case.execute(DeleteCourseCommand(actor=actor, course_id=course.id))

    assert course.id not in uow.courses.items
    assert module.id not in uow.modules.items
    assert section.id not in uow.sections.items
    assert lecture.id not in uow.lectures.items
    assert question.id not in uow.questions.items
    assert answer_option.id not in uow.answer_options.items


async def test_delete_course_raises_not_found_when_course_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteCourseUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(CourseNotFoundError):
        await use_case.execute(DeleteCourseCommand(actor=actor, course_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_create_module_adds_module_to_course_and_commits() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)

    use_case = CreateModuleUseCase(uow=uow)
    result = await use_case.execute(
        CreateModuleCommand(
            actor=actor,
            course_id=course.id,
            title='Module 1',
            description='Module description',
            position=1,
        )
    )

    assert result.id in uow.modules.items
    assert result.id in course.module_ids
    assert uow.committed is True


async def test_create_module_raises_not_found_when_course_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateModuleUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(CourseNotFoundError):
        await use_case.execute(
            CreateModuleCommand(
                actor=actor,
                course_id=uuid4(),
                title='Module 1',
                description='Module description',
                position=1,
            )
        )


async def test_update_module_changes_existing_module() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)

    use_case = UpdateModuleUseCase(uow=uow)
    result = await use_case.execute(
        UpdateModuleCommand(
            actor=actor,
            module_id=module.id,
            title='New module',
            description='New description',
            position=2,
        )
    )

    assert result.title == 'New module'
    assert result.description == 'New description'
    assert result.position == 2
    assert uow.committed is True


async def test_update_module_raises_not_found_when_module_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateModuleUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(ModuleNotFoundError):
        await use_case.execute(
            UpdateModuleCommand(
                actor=actor,
                module_id=uuid4(),
                title='New module',
                description='New description',
                position=2,
            )
        )


async def test_delete_module_existing_module() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteModuleUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    lecture = make_owned_lecture(section)
    await uow.lectures.add(lecture)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option)

    await use_case.execute(DeleteModuleCommand(actor=actor, module_id=module.id))

    assert module.id not in uow.courses.items[module.course_id].module_ids
    assert module.id not in uow.modules.items
    assert section.id not in uow.sections.items
    assert lecture.id not in uow.lectures.items
    assert question.id not in uow.questions.items
    assert answer_option.id not in uow.answer_options.items


async def test_delete_module_raises_not_found_when_module_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteModuleUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(ModuleNotFoundError):
        await use_case.execute(DeleteModuleCommand(actor=actor, module_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_create_section_adds_section_to_module_and_commits() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)

    use_case = CreateSectionUseCase(uow=uow)
    result = await use_case.execute(
        CreateSectionCommand(
            actor=actor,
            module_id=module.id,
            title='Section 1',
            description='Section description',
            position=1,
        )
    )

    assert result.id in uow.sections.items
    assert result.id in module.section_ids
    assert uow.committed is True


async def test_create_section_raises_not_found_when_module_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateSectionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(ModuleNotFoundError):
        await use_case.execute(
            CreateSectionCommand(
                actor=actor,
                module_id=uuid4(),
                title='Section 1',
                description='Section description',
                position=1,
            )
        )


async def test_update_section_changes_existing_section() -> None:
    uow = FakeUnitOfWork()
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)

    use_case = UpdateSectionUseCase(uow=uow)
    result = await use_case.execute(
        UpdateSectionCommand(
            actor=actor,
            section_id=section.id,
            title='New section',
            description='New description',
            position=2,
        )
    )

    assert result.title == 'New section'
    assert result.description == 'New description'
    assert result.position == 2
    assert uow.committed is True


async def test_update_section_raises_not_found_when_section_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateSectionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(SectionNotFoundError):
        await use_case.execute(
            UpdateSectionCommand(
                actor=actor,
                section_id=uuid4(),
                title='New section',
                description='New description',
                position=2,
            )
        )


async def test_delete_section_existing_section() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteSectionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    lecture = make_owned_lecture(section)
    await uow.lectures.add(lecture)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option)

    await use_case.execute(DeleteSectionCommand(actor=actor, section_id=section.id))
    assert section.id not in uow.sections.items
    assert section.id not in uow.modules.items[section.module_id].section_ids
    assert lecture.id not in uow.lectures.items
    assert question.id not in uow.questions.items
    assert answer_option.id not in uow.answer_options.items
    assert uow.committed is True
    assert uow.rolled_back is False


async def test_delete_section_raises_not_found_when_section_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteSectionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(SectionNotFoundError):
        await use_case.execute(DeleteSectionCommand(actor=actor, section_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_create_lecture_adds_lecture_to_section_and_commits() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateLectureUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)

    result = await use_case.execute(
        CreateLectureCommand(
            actor=actor,
            section_id=section.id,
            title='Lecture 1',
            content='Lecture content',
            position=1,
        )
    )

    assert result.id in uow.lectures.items
    assert result.id in section.lecture_ids
    assert uow.committed is True


async def test_create_lecture_raises_not_found_when_section_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateLectureUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(SectionNotFoundError):
        await use_case.execute(
            CreateLectureCommand(
                actor=actor,
                section_id=uuid4(),
                title='Lecture 1',
                content='Lecture content',
                position=1,
            )
        )


async def test_update_lecture_changes_existing_lecture() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateLectureUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    lecture = make_owned_lecture(section)
    await uow.lectures.add(lecture)

    result = await use_case.execute(
        UpdateLectureCommand(
            actor=actor,
            lecture_id=lecture.id,
            title='New lecture',
            content='New content',
            position=2,
        )
    )

    assert result.title == 'New lecture'
    assert result.content == 'New content'
    assert result.position == 2
    assert uow.committed is True


async def test_update_lecture_raises_not_found_when_lecture_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateLectureUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(LectureNotFoundError):
        await use_case.execute(
            UpdateLectureCommand(
                actor=actor,
                lecture_id=uuid4(),
                title='New lecture',
                content='New content',
                position=2,
            )
        )


async def test_delete_lecture_existing_lecture() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteLectureUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    lecture = make_owned_lecture(section)
    await uow.lectures.add(lecture)

    await use_case.execute(DeleteLectureCommand(actor=actor, lecture_id=lecture.id))
    assert lecture.id not in uow.lectures.items
    assert lecture.id not in uow.sections.items[lecture.section_id].lecture_ids
    assert uow.committed is True
    assert uow.rolled_back is False


async def test_delete_lecture_raises_not_found_when_lecture_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteLectureUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(LectureNotFoundError):
        await use_case.execute(DeleteLectureCommand(actor=actor, lecture_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_create_question_adds_question_to_section_and_commits() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateQuestionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)

    result = await use_case.execute(
        CreateQuestionCommand(
            actor=actor,
            section_id=section.id,
            text='Question 1',
            position=1,
            question_type=QuestionType.SINGLE_CHOICE,
            max_attempts=1,
            reward_points=5,
        )
    )

    assert result.id in uow.questions.items
    assert result.id in section.question_ids
    assert uow.committed is True


async def test_create_question_raises_not_found_when_section_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateQuestionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(SectionNotFoundError):
        await use_case.execute(
            CreateQuestionCommand(
                actor=actor,
                section_id=uuid4(),
                text='Question 1',
                position=1,
                question_type=QuestionType.SINGLE_CHOICE,
                max_attempts=1,
                reward_points=5,
            )
        )


async def test_update_question_changes_existing_question() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateQuestionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)

    result = await use_case.execute(
        UpdateQuestionCommand(
            actor=actor,
            question_id=question.id,
            text='New question',
            position=2,
            question_type=QuestionType.MULTIPLE_CHOICE,
            max_attempts=2,
            reward_points=10,
        )
    )

    assert result.text == 'New question'
    assert result.position == 2
    assert result.question_type is QuestionType.MULTIPLE_CHOICE
    assert result.max_attempts == 2
    assert result.reward_points == 10
    assert result.id in section.question_ids
    assert uow.committed is True


async def test_update_question_raises_not_found_when_question_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateQuestionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(QuestionNotFoundError):
        await use_case.execute(
            UpdateQuestionCommand(
                actor=actor,
                question_id=uuid4(),
                text='New question',
                position=2,
                question_type=QuestionType.MULTIPLE_CHOICE,
                max_attempts=2,
                reward_points=10,
            )
        )


async def test_delete_question_existing_question() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteQuestionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option)

    await use_case.execute(DeleteQuestionCommand(actor=actor, question_id=question.id))
    assert question.id not in uow.questions.items
    assert question.id not in uow.sections.items[question.section_id].question_ids
    assert answer_option.id not in uow.answer_options.items
    assert uow.committed is True
    assert uow.rolled_back is False


async def test_delete_question_raises_not_found_when_question_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteQuestionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(QuestionNotFoundError):
        await use_case.execute(DeleteQuestionCommand(actor=actor, question_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_delete_question_raises_already_used_when_attempts_exist() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteQuestionUseCase(uow=uow)
    actor = make_author()
    student = make_student()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section, question_type=QuestionType.MULTIPLE_CHOICE)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option)
    question_attempt = make_question_attempt(
        question_id=question.id, student_id=student.id, selected_option_ids=[answer_option.id]
    )
    await uow.question_attempts.add(question_attempt)

    with pytest.raises(QuestionAlreadyUsedError):
        await use_case.execute(DeleteQuestionCommand(actor=actor, question_id=question.id))
    assert uow.committed is False
    assert question.id in uow.questions.items


async def test_create_answer_option_adds_answer_option_to_question_and_commits() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)

    result = await use_case.execute(
        CreateAnswerOptionCommand(
            actor=actor,
            question_id=question.id,
            text='Answer option 1',
            position=1,
            is_correct=True,
        )
    )

    assert result.id in uow.answer_options.items
    assert result.id in question.answer_option_ids
    assert uow.committed is True


async def test_create_answer_option_raises_not_found_when_question_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = CreateAnswerOptionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(QuestionNotFoundError):
        await use_case.execute(
            CreateAnswerOptionCommand(
                actor=actor,
                question_id=uuid4(),
                text='Answer option 1',
                position=1,
                is_correct=True,
            )
        )


async def test_update_answer_option_changes_existing_answer_option() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option)

    result = await use_case.execute(
        UpdateAnswerOptionCommand(
            actor=actor,
            answer_option_id=answer_option.id,
            text='New answer option',
            position=2,
            is_correct=False,
        )
    )

    assert result.text == 'New answer option'
    assert result.position == 2
    assert result.is_correct is False
    assert result.id in question.answer_option_ids
    assert uow.committed is True


async def test_update_answer_option_raises_not_found_when_answer_option_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = UpdateAnswerOptionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(AnswerOptionNotFoundError):
        await use_case.execute(
            UpdateAnswerOptionCommand(
                actor=actor,
                answer_option_id=uuid4(),
                text='New answer option',
                position=2,
                is_correct=False,
            )
        )


async def test_delete_answer_option_existing_answer_option() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option_1 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_1)
    answer_option_2 = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option_2)
    answer_option_3 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_3)

    await use_case.execute(
        DeleteAnswerOptionCommand(actor=actor, answer_option_id=answer_option_1.id)
    )
    assert answer_option_1.id not in uow.answer_options.items
    assert (
        answer_option_1.id
        not in uow.questions.items[answer_option_1.question_id].answer_option_ids
    )
    assert uow.committed is True
    assert uow.rolled_back is False


async def test_delete_answer_option_raises_not_found_when_answer_option_is_missing() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()

    with pytest.raises(AnswerOptionNotFoundError):
        await use_case.execute(DeleteAnswerOptionCommand(actor=actor, answer_option_id=uuid4()))
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_delete_answer_option_raises_invalid_question_when_options_below_minimum_count() -> (
    None
):
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option_1 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_1)
    answer_option_2 = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option_2)

    with pytest.raises(InvalidQuestionError):
        await use_case.execute(
            DeleteAnswerOptionCommand(actor=actor, answer_option_id=answer_option_1.id)
        )
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_delete_answer_option_raises_invalid_question_without_correct_option() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section)
    await uow.questions.add(question)
    answer_option_1 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_1)
    answer_option_2 = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option_2)
    answer_option_3 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_3)

    with pytest.raises(InvalidQuestionError):
        await use_case.execute(
            DeleteAnswerOptionCommand(actor=actor, answer_option_id=answer_option_2.id)
        )
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_delete_answer_option_raises_invalid_question_when_multiple_choice_has_fewer_required_correct_option(  # noqa: E501
) -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section, question_type=QuestionType.MULTIPLE_CHOICE)
    await uow.questions.add(question)
    answer_option_1 = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option_1)
    answer_option_2 = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option_2)
    answer_option_3 = make_owned_answer_option(question)
    await uow.answer_options.add(answer_option_3)

    with pytest.raises(InvalidQuestionError):
        await use_case.execute(
            DeleteAnswerOptionCommand(actor=actor, answer_option_id=answer_option_2.id)
        )
    assert uow.committed is False
    assert uow.rolled_back is True


async def test_delete_answer_option_raises_already_used_when_attempts_exist() -> None:
    uow = FakeUnitOfWork()
    use_case = DeleteAnswerOptionUseCase(uow=uow)
    actor = make_author()
    student = make_student()
    course = make_owned_course(actor)
    await uow.courses.add(course)
    module = make_owned_module(course)
    await uow.modules.add(module)
    section = make_owned_section(module)
    await uow.sections.add(section)
    question = make_owned_question(section, question_type=QuestionType.MULTIPLE_CHOICE)
    await uow.questions.add(question)
    answer_option = make_owned_answer_option(question, is_correct=True)
    await uow.answer_options.add(answer_option)
    question_attempt = make_question_attempt(
        question_id=question.id, student_id=student.id, selected_option_ids=[answer_option.id]
    )
    await uow.question_attempts.add(question_attempt)

    with pytest.raises(QuestionAlreadyUsedError):
        await use_case.execute(
            DeleteAnswerOptionCommand(actor=actor, answer_option_id=answer_option.id)
        )
    assert uow.committed is False
    assert answer_option.id in uow.answer_options.items
