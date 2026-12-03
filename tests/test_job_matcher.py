from ai_engine.job_matcher import match_job


def test_match_job_with_partial_skills():
    candidate = ["Python", "FastAPI", "SQL", "Docker"]
    job = "Python FastAPI SQL AWS Kubernetes"

    result = match_job(candidate, job)

    assert result["match_score"] == 60
    assert set(result["matched_skills"]) == {
        "Python", "FastAPI", "SQL"
    }
    assert set(result["missing_skills"]) == {
        "AWS", "Kubernetes"
    }


def test_match_job_with_no_matching_skills():
    result = match_job(
        ["Java"],
        "Python FastAPI"
    )

    assert result["match_score"] == 0
    assert result["matched_skills"] == []
    assert set(result["missing_skills"]) == {
        "Python", "FastAPI"
    }


def test_match_job_with_empty_candidate():
    result = match_job([], "Python FastAPI")

    assert result["match_score"] == 0
    assert result["matched_skills"] == []


def test_match_job_with_empty_description():
    result = match_job(["Python"], "")

    assert result["match_score"] == 0
    assert result["missing_skills"] == []


def test_match_job_with_no_known_requirements():
    result = match_job(
        ["Python"],
        "Good communication and teamwork"
    )

    assert result["match_score"] == 0
    assert result["total_required_skills"] == 0