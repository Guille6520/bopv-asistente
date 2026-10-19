from bopv_assistant import daily


def test_demo_questions_file_is_usable():
    questions = daily.load_questions(100)
    assert len(questions) >= 5
    assert all(q.endswith("?") or len(q) > 20 for q in questions)
    assert not any(q.startswith("#") for q in questions)


def test_limit_is_respected():
    assert len(daily.load_questions(3)) == 3
