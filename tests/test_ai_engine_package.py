from ai_engine import (
    extract_skills,
    analyze_resume,
    match_job,
    recommend_jobs
)


def test_public_imports():
    assert callable(extract_skills)
    assert callable(analyze_resume)
    assert callable(match_job)
    assert callable(recommend_jobs)


def test_full_ai_engine_workflow():
    resume_text = (
        "Nishchal Dagar\n"
        "nishchal@example.com\n"
        "9876543210\n"
        "Python FastAPI SQL Docker"
    )

    profile = analyze_resume(resume_text)

    jobs = [
        {
            "id": 1,
            "title": "Backend Developer",
            "company": "Tech A",
            "description": "Python FastAPI SQL"
        },
        {
            "id": 2,
            "title": "Data Analyst",
            "company": "Tech B",
            "description": "Python SQL Power BI"
        }
    ]

    recommendations = recommend_jobs(profile, jobs)

    assert profile["name"] == "Nishchal Dagar"
    assert len(recommendations) == 2
    assert recommendations[0]["match_score"] == 100
    assert recommendations[1]["match_score"] == 67