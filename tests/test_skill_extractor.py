from ai_engine.skill_extractor import extract_skills


def test_extract_multiple_skills():
    text = "Python, FastAPI, PostgreSQL and Docker"

    result = extract_skills(text)

    assert result == [
        "Python",
        "FastAPI",
        "PostgreSQL",
        "Docker"
    ]


def test_extract_empty_text():
    assert extract_skills("") == []


def test_extract_no_skills():
    assert extract_skills("I enjoy reading books") == []


def test_extract_case_insensitive():
    result = extract_skills("PYTHON python FASTAPI")

    assert result == ["Python", "FastAPI"]


def test_extract_duplicate_skill_once():
    result = extract_skills("Python Python PYTHON")

    assert result == ["Python"]