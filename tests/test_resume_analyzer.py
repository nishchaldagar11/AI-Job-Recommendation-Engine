from ai_engine.resume_analyzer import analyze_resume


def test_analyze_resume():
    text = (
        "Nishchal Dagar\n"
        "nishchal@example.com\n"
        "9876543210\n"
        "Python FastAPI PostgreSQL Docker"
    )

    result = analyze_resume(text)

    assert result["name"] == "Nishchal Dagar"
    assert result["email"] == "nishchal@example.com"
    assert result["phone"] == "9876543210"
    assert "Python" in result["skills"]
    assert result["total_skills"] == 4


def test_analyze_empty_resume():
    result = analyze_resume("")

    assert result["name"] is None
    assert result["email"] is None
    assert result["phone"] is None
    assert result["skills"] == []
    assert result["total_skills"] == 0


def test_analyze_resume_without_skills():
    result = analyze_resume(
        "Nishchal Dagar\nnishchal@example.com\n9876543210"
    )

    assert result["skills"] == []
    assert result["total_skills"] == 0