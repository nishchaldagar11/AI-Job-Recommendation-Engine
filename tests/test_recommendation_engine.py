from ai_engine.recommendation_engine import recommend_jobs


def test_recommend_jobs_ranking():
    candidate = {
        "skills": ["Python", "FastAPI", "SQL"]
    }

    jobs = [
        {
            "id": 1,
            "title": "Python Backend Developer",
            "company": "Tech A",
            "description": "Python FastAPI SQL"
        },
        {
            "id": 2,
            "title": "Data Analyst",
            "company": "Tech B",
            "description": "Python SQL Power BI Tableau"
        },
        {
            "id": 3,
            "title": "Java Developer",
            "company": "Tech C",
            "description": "Java Spring Boot"
        }
    ]

    result = recommend_jobs(candidate, jobs)

    assert len(result) == 3
    assert result[0]["job_id"] == 1
    assert result[0]["match_score"] == 100
    assert result[1]["job_id"] == 2
    assert result[1]["match_score"] == 50
    assert result[2]["job_id"] == 3
    assert result[2]["match_score"] == 0


def test_recommend_jobs_empty_profile():
    result = recommend_jobs({}, [{"id": 1, "description": "Python"}])

    assert result == []


def test_recommend_jobs_empty_jobs():
    result = recommend_jobs({"skills": ["Python"]}, [])

    assert result == []


def test_recommend_jobs_without_skills():
    result = recommend_jobs(
        {"skills": []},
        [{"id": 1, "description": "Python"}]
    )

    assert result == []


def test_recommend_jobs_top_n_limit():
    candidate = {"skills": ["Python"]}

    jobs = [
        {"id": 1, "description": "Python"},
        {"id": 2, "description": "Java"}
    ]

    result = recommend_jobs(candidate, jobs, top_n=1)

    assert len(result) == 1
    assert result[0]["job_id"] == 1