from types import SimpleNamespace
from uuid import uuid4

from httpx import AsyncClient


async def test_get_courses_returns_public_list(
    client: AsyncClient, seeded_course_tree: SimpleNamespace
) -> None:
    response = await client.get('/api/courses')

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]['title'] == seeded_course_tree.course_title


async def test_get_course_returns_single_course(
    client: AsyncClient, seeded_course_tree: SimpleNamespace
) -> None:
    response = await client.get(f'/api/courses/{seeded_course_tree.course_id}')

    assert response.status_code == 200
    payload = response.json()
    assert payload['id'] == seeded_course_tree.course_id
    assert payload['title'] == seeded_course_tree.course_title


async def test_get_course_returns_404_when_course_is_missing(client: AsyncClient) -> None:
    response = await client.get(f'/api/courses/{uuid4()}')

    assert response.status_code == 404
    payload = response.json()
    assert payload['error'] == 'course_not_found'


async def test_get_course_structure_returns_modules_sections_and_lectures(
    client: AsyncClient, seeded_course_tree: SimpleNamespace
) -> None:
    response = await client.get(f'/api/courses/{seeded_course_tree.course_id}/structure')

    assert response.status_code == 200
    payload = response.json()
    assert payload['title'] == seeded_course_tree.course_title
    assert len(payload['modules']) == 1
    assert len(payload['modules'][0]['sections']) == 1
    assert len(payload['modules'][0]['sections'][0]['lectures']) == 1


async def test_get_lecture_returns_full_content(
    client: AsyncClient, seeded_course_tree: SimpleNamespace
) -> None:
    response = await client.get(f'/api/lectures/{seeded_course_tree.lecture_id}')

    assert response.status_code == 200
    payload = response.json()
    assert payload['id'] == seeded_course_tree.lecture_id
    assert payload['content'] == seeded_course_tree.lecture_content


async def test_delete_lecture_removes_lecture(
    client: AsyncClient, seeded_course_tree: SimpleNamespace, admin_auth_headers: dict[str, str]
) -> None:
    delete_response = await client.delete(
        f'/api/admin/lectures/{seeded_course_tree.lecture_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    lecture_response = await client.get(f'/api/lectures/{seeded_course_tree.lecture_id}')
    assert lecture_response.status_code == 404
    lecture_response_payload = lecture_response.json()
    assert lecture_response_payload['error'] == 'lecture_not_found'
    assert lecture_response_payload['message'] == 'Lecture not found.'

    course_structure_response = await client.get(
        f'/api/courses/{seeded_course_tree.course_id}/structure'
    )
    assert course_structure_response.status_code == 200
    course_structure_response_payload = course_structure_response.json()
    assert course_structure_response_payload['title'] == seeded_course_tree.course_title
    assert len(course_structure_response_payload['modules']) == 1
    assert len(course_structure_response_payload['modules'][0]['sections']) == 1
    assert len(course_structure_response_payload['modules'][0]['sections'][0]['lectures']) == 0


async def test_delete_section_removes_section_with_its_lectures(
    client: AsyncClient, seeded_course_tree: SimpleNamespace, admin_auth_headers: dict[str, str]
) -> None:
    delete_response = await client.delete(
        f'/api/admin/sections/{seeded_course_tree.section_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    course_structure_response = await client.get(
        f'/api/courses/{seeded_course_tree.course_id}/structure'
    )
    assert course_structure_response.status_code == 200
    course_structure_response_payload = course_structure_response.json()
    assert course_structure_response_payload['title'] == seeded_course_tree.course_title
    assert len(course_structure_response_payload['modules']) == 1
    assert len(course_structure_response_payload['modules'][0]['sections']) == 0


async def test_delete_module_removes_module_with_its_sections_and_lectures(
    client: AsyncClient, seeded_course_tree: SimpleNamespace, admin_auth_headers: dict[str, str]
) -> None:
    delete_response = await client.delete(
        f'/api/admin/modules/{seeded_course_tree.module_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    course_structure_response = await client.get(
        f'/api/courses/{seeded_course_tree.course_id}/structure'
    )
    assert course_structure_response.status_code == 200
    course_structure_response_payload = course_structure_response.json()
    assert course_structure_response_payload['title'] == seeded_course_tree.course_title
    assert len(course_structure_response_payload['modules']) == 0


async def test_delete_course_removes_course_with_its_modules_sections_and_lectures(
    client: AsyncClient, seeded_course_tree: SimpleNamespace, admin_auth_headers: dict[str, str]
) -> None:
    delete_response = await client.delete(
        f'/api/admin/courses/{seeded_course_tree.course_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    course_structure_response = await client.get(
        f'/api/courses/{seeded_course_tree.course_id}/structure'
    )
    assert course_structure_response.status_code == 404
    course_structure_response_payload = course_structure_response.json()
    assert course_structure_response_payload['error'] == 'course_not_found'
    assert course_structure_response_payload['message'] == 'Course not found.'


async def test_delete_question_removes_question_with_its_answer_options(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    admin_auth_headers: dict[str, str],
) -> None:
    delete_response = await client.delete(
        f'/api/admin/questions/{seeded_interactive_tree.single_choice_question_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    course_structure_response = await client.get(
        f'/api/courses/{seeded_interactive_tree.course_id}/structure'
    )
    assert course_structure_response.status_code == 200
    course_structure_response_payload = course_structure_response.json()
    assert course_structure_response_payload['id'] == seeded_interactive_tree.course_id
    assert len(course_structure_response_payload['modules']) == 1
    assert len(course_structure_response_payload['modules'][0]['sections']) == 1
    assert len(course_structure_response_payload['modules'][0]['sections'][0]['lectures']) == 1
    question_ids = course_structure_response_payload['modules'][0]['sections'][0]['question_ids']
    assert seeded_interactive_tree.single_choice_question_id not in question_ids
    assert seeded_interactive_tree.multiple_choice_question_id in question_ids

    delete_wrong_answer_option_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_1_id}',
        headers=admin_auth_headers,
    )
    assert delete_wrong_answer_option_response.status_code == 404
    delete_answer_option_response_payload = delete_wrong_answer_option_response.json()
    assert delete_answer_option_response_payload['error'] == 'answer_option_not_found'
    assert delete_answer_option_response_payload['message'] == 'Answer option not found.'

    delete_correct_answer_option_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_correct_option_id}',
        headers=admin_auth_headers,
    )
    assert delete_correct_answer_option_response.status_code == 404
    delete_correct_answer_option_response_payload = delete_correct_answer_option_response.json()
    assert delete_correct_answer_option_response_payload['error'] == 'answer_option_not_found'
    assert delete_correct_answer_option_response_payload['message'] == 'Answer option not found.'


async def test_delete_question_raises_already_used_when_attempts_exist(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    seeded_question_attempt: SimpleNamespace,
    author_auth_headers: dict[str, str],
) -> None:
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

    structure_response_after_attempt_delete_question = await client.get(
        f'/api/courses/{seeded_interactive_tree.course_id}/structure'
    )
    assert structure_response_after_attempt_delete_question.status_code == 200
    structure_response_payload = structure_response_after_attempt_delete_question.json()
    assert (
        seeded_interactive_tree.single_choice_question_id
        in (structure_response_payload['modules'][0]['sections'][0]['question_ids'])
    )


async def test_delete_answer_option_removes_answer_option(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    admin_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
) -> None:
    delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_1_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 204

    repeat_delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_1_id}',
        headers=admin_auth_headers,
    )
    assert repeat_delete_response.status_code == 404
    repeat_delete_response_payload = repeat_delete_response.json()
    assert repeat_delete_response_payload['error'] == 'answer_option_not_found'
    assert repeat_delete_response_payload['message'] == 'Answer option not found.'

    check_count_answer_option_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert check_count_answer_option_response.status_code == 200
    assert len(check_count_answer_option_response.json()['answer_options']) == 2


async def test_delete_answer_option_raises_invalid_question_when_question_has_less_two_options(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    admin_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
) -> None:
    first_delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_1_id}',
        headers=admin_auth_headers,
    )
    assert first_delete_response.status_code == 204

    second_delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_wrong_option_2_id}',
        headers=admin_auth_headers,
    )
    assert second_delete_response.status_code == 400
    second_delete_response_payload = second_delete_response.json()
    assert second_delete_response_payload['error'] == 'domain_error'
    assert second_delete_response_payload['message'] == (
        'Question must have at least two answer options.'
    )

    check_count_answer_option_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert check_count_answer_option_response.status_code == 200
    assert len(check_count_answer_option_response.json()['answer_options']) == 2


async def test_delete_answer_option_raises_invalid_question_when_question_has_not_correct_option(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    admin_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
) -> None:
    delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.single_choice_question_correct_option_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 400
    delete_response_payload = delete_response.json()
    assert delete_response_payload['error'] == 'domain_error'
    assert delete_response_payload['message'] == (
        'Question must have at least one correct answer option.'
    )

    check_count_answer_option_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.single_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert check_count_answer_option_response.status_code == 200
    assert len(check_count_answer_option_response.json()['answer_options']) == 3


async def test_delete_answer_option_raises_invalid_question_when_multiple_choice_question_has_fewer_two_correct_option(  # noqa: E501
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    admin_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
) -> None:
    delete_response = await client.delete(
        f'/api/admin/answer-options/{seeded_interactive_tree.multiple_choice_question_correct_option_2_id}',
        headers=admin_auth_headers,
    )
    assert delete_response.status_code == 400
    delete_response_payload = delete_response.json()
    assert delete_response_payload['error'] == 'domain_error'
    assert delete_response_payload['message'] == (
        'Multiple choice question must have at least two correct answer options.'
    )

    check_count_answer_option_response = await client.get(
        f'/api/learning/questions/{seeded_interactive_tree.multiple_choice_question_id}/attempt',
        headers=student_auth_headers,
    )
    assert check_count_answer_option_response.status_code == 200
    assert len(check_count_answer_option_response.json()['answer_options']) == 3


async def test_delete_answer_option_raises_already_used_when_attempts_exist(
    client: AsyncClient,
    seeded_interactive_tree: SimpleNamespace,
    seeded_question_attempt: SimpleNamespace,
    author_auth_headers: dict[str, str],
    student_auth_headers: dict[str, str],
) -> None:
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
