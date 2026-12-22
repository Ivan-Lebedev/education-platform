from types import SimpleNamespace

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.infrastructure.database.models import ProgressModel, QuestionAttemptModel


async def test_interactive_flow_from_author_setup_to_student_progress(
    client: AsyncClient,
    author_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    course_response = await client.post(
        '/api/admin/courses',
        headers=author_auth_headers,
        json={
            'title': 'Interactive FastAPI',
            'description': 'Course with questions inside sections.',
        },
    )
    course_id = course_response.json()['id']

    module_response = await client.post(
        f'/api/admin/courses/{course_id}/modules',
        headers=author_auth_headers,
        json={'title': 'HTTP', 'description': 'Methods', 'position': 1},
    )
    module_id = module_response.json()['id']

    section_response = await client.post(
        f'/api/admin/modules/{module_id}/sections',
        headers=author_auth_headers,
        json={'title': 'Basics', 'description': 'Intro', 'position': 1},
    )
    section_id = section_response.json()['id']

    question_response = await client.post(
        f'/api/admin/sections/{section_id}/questions',
        headers=author_auth_headers,
        json={
            'text': 'Which method reads a resource?',
            'position': 1,
            'question_type': 'single_choice',
            'max_attempts': 2,
            'reward_points': 5,
        },
    )
    question_id = question_response.json()['id']

    await client.post(
        f'/api/admin/questions/{question_id}/answer-options',
        headers=author_auth_headers,
        json={'text': 'POST', 'position': 1, 'is_correct': False},
    )
    correct_option_response = await client.post(
        f'/api/admin/questions/{question_id}/answer-options',
        headers=author_auth_headers,
        json={'text': 'GET', 'position': 2, 'is_correct': True},
    )
    correct_option_id = correct_option_response.json()['id']

    start_response = await client.get(
        f'/api/learning/questions/{question_id}/attempt',
        headers=student_auth_headers,
    )
    assert start_response.status_code == 200

    submit_response = await client.post(
        f'/api/learning/questions/{question_id}/attempts',
        headers=student_auth_headers,
        json={'selected_option_ids': [correct_option_id]},
    )
    assert submit_response.status_code == 201

    async with session_factory() as session:
        attempts = (await session.execute(select(QuestionAttemptModel))).scalars().all()
        progress_items = (await session.execute(select(ProgressModel))).scalars().all()

    assert len(attempts) == 1
    assert len(progress_items) == 1
    assert progress_items[0].total_points == 5


async def test_interactive_flow_from_author_setup_questions_to_author_delete_questions(
    client: AsyncClient,
    author_auth_headers: dict[str, str],
) -> None:
    # Создание курса.
    course_response = await client.post(
        '/api/admin/courses',
        headers=author_auth_headers,
        json={
            'title': 'Interactive FastAPI',
            'description': 'Course with questions inside sections.',
        },
    )
    assert course_response.status_code == 201
    course_id = course_response.json()['id']
    # Создание модуля.
    module_response = await client.post(
        f'/api/admin/courses/{course_id}/modules',
        headers=author_auth_headers,
        json={'title': 'HTTP', 'description': 'Methods', 'position': 1},
    )
    assert module_response.status_code == 201
    module_id = module_response.json()['id']
    # Создание раздела.
    section_response = await client.post(
        f'/api/admin/modules/{module_id}/sections',
        headers=author_auth_headers,
        json={'title': 'Basics', 'description': 'Intro', 'position': 1},
    )
    assert section_response.status_code == 201
    section_id = section_response.json()['id']
    # Создание вопроса.
    question_response = await client.post(
        f'/api/admin/sections/{section_id}/questions',
        headers=author_auth_headers,
        json={
            'text': 'Which method reads a resource?',
            'position': 1,
            'question_type': 'single_choice',
            'max_attempts': 2,
            'reward_points': 5,
        },
    )
    assert question_response.status_code == 201
    question_id = question_response.json()['id']
    # Создание неверного ответа на вопрос.
    wrong_option_response = await client.post(
        f'/api/admin/questions/{question_id}/answer-options',
        headers=author_auth_headers,
        json={'text': 'POST', 'position': 1, 'is_correct': False},
    )
    assert wrong_option_response.status_code == 201
    wrong_option_id = wrong_option_response.json()['id']
    # Создание неверного ответа на вопрос.
    await client.post(
        f'/api/admin/questions/{question_id}/answer-options',
        headers=author_auth_headers,
        json={'text': 'POST', 'position': 2, 'is_correct': False},
    )
    # Создание верного ответа на вопрос.
    await client.post(
        f'/api/admin/questions/{question_id}/answer-options',
        headers=author_auth_headers,
        json={'text': 'GET', 'position': 3, 'is_correct': True},
    )
    # Удаление неверного ответа на вопрос.
    delete_answer_option_response = await client.delete(
        f'/api/admin/answer-options/{wrong_option_id}',
        headers=author_auth_headers,
    )
    assert delete_answer_option_response.status_code == 204
    # Попытка повторного удаления неверного ответа на вопрос.
    repeated_delete_answer_option_response = await client.delete(
        f'/api/admin/answer-options/{wrong_option_id}',
        headers=author_auth_headers,
    )
    assert repeated_delete_answer_option_response.status_code == 404
    # Удаление вопроса.
    delete_question_response = await client.delete(
        f'/api/admin/questions/{question_id}',
        headers=author_auth_headers,
    )
    assert delete_question_response.status_code == 204
    # Проверка того, что удаленный вопрос отсутствует в структуре курса.
    structure_response = await client.get(f'/api/courses/{course_id}/structure')
    assert structure_response.status_code == 200
    structure_payload = structure_response.json()
    assert len(structure_payload['modules']) == 1
    assert len(structure_payload['modules'][0]['sections']) == 1
    assert question_id not in structure_payload['modules'][0]['sections'][0]['question_ids']


async def test_answered_question_and_its_answer_option_cannot_be_deleted(
    client: AsyncClient,
    author_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
    seeded_interactive_tree: SimpleNamespace,
) -> None:
    """
    Ответ студента блокирует удаление вопроса и его вариантов ответа.

    Удаляется неверный вариант: конфигурация после его удаления осталась бы
    валидной, поэтому отказ вызван наличием попыток, а не правилами конфигурации.
    """

    # Проверка возможности ответа на вопрос.
    start_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert start_response.status_code == 200
    # Отправка ответа на вопрос.
    submit_response = await client.post(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempts',
        headers=student_auth_headers,
        json={
            'selected_option_ids': [
                seeded_interactive_tree.single_choice_question_correct_option_id
            ]
        },
    )
    assert submit_response.status_code == 201
    # Попытка удаления вопроса, имеющего попытки ответов.
    delete_question_response = await client.delete(
        f'/api/admin/questions/{seeded_interactive_tree.single_choice_question_id}',
        headers=author_auth_headers,
    )
    assert delete_question_response.status_code == 400
    delete_question_response_payload = delete_question_response.json()
    assert delete_question_response_payload['error'] == 'application_error'
    assert delete_question_response_payload['message'] == (
        'Question already has student attempts and cannot be removed safely.'
    )
    # Проверка структуры курса после попытки удаления вопроса, имеющего попытки ответа.
    structure_response_after_attempt_delete_question = await client.get(
        f'/api/courses/{seeded_interactive_tree.course_id}/structure'
    )
    assert structure_response_after_attempt_delete_question.status_code == 200
    structure_response_payload = structure_response_after_attempt_delete_question.json()
    assert (
        seeded_interactive_tree.single_choice_question_id
        in (structure_response_payload['modules'][0]['sections'][0]['question_ids'])
    )
    # Попытка удаления варианта ответа у вопроса, имеющего попытки ответов.
    delete_answer_option_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_2_id}',
        headers=author_auth_headers,
    )
    assert delete_answer_option_response.status_code == 400
    delete_answer_option_response_payload = delete_answer_option_response.json()
    assert delete_answer_option_response_payload['error'] == 'application_error'
    assert delete_answer_option_response_payload['message'] == (
        'Answer option already has student attempts and answer option cannot be removed safely.'
    )
    # Проверка того, что вариант ответа на вопрос, имеющий попытки ответа, не удален.
    attempt_after_delete_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert attempt_after_delete_response.status_code == 200
    attempt_after_delete_response_payload = attempt_after_delete_response.json()
    available_answer_option_ids = [
        option['id'] for option in attempt_after_delete_response_payload['answer_options']
    ]
    assert (
        seeded_interactive_tree.single_choice_question_wrong_option_2_id
        in available_answer_option_ids
    )
