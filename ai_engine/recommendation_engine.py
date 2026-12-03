from ai_engine.job_matcher import match_job


def recommend_jobs(
    candidate_profile: dict,
    jobs: list[dict],
    top_n: int = 10
) -> list[dict]:
    """
    Rank jobs based on candidate skill matching.
    """

    if not candidate_profile or not jobs:
        return []

    candidate_skills = candidate_profile.get("skills", [])

    if not candidate_skills:
        return []

    recommendations = []

    for job in jobs:

        job_description = job.get("description", "")

        match_result = match_job(
            candidate_skills,
            job_description
        )

        recommendations.append({
            "job_id": job.get("id"),
            "title": job.get("title"),
            "company": job.get("company"),
            "match_score": match_result["match_score"],
            "matched_skills": match_result["matched_skills"],
            "missing_skills": match_result["missing_skills"],
            "total_required_skills": match_result["total_required_skills"]
        })

    recommendations.sort(
        key=lambda job: job["match_score"],
        reverse=True
    )

    return recommendations[:max(0, top_n)]