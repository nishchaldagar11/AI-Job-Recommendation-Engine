from ai_engine.skill_extractor import extract_skills


def match_job(candidate_skills: list[str], job_description: str) -> dict:
    """
    Calculate an explainable skill-based job match score.
    """

    if not candidate_skills or not job_description:
        return {
            "match_score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "total_required_skills": 0
        }

    required_skills = extract_skills(job_description)

    candidate_skill_map = {
        skill.lower(): skill for skill in candidate_skills
    }

    required_skill_map = {
        skill.lower(): skill for skill in required_skills
    }

    matched_skills = [
        required_skill_map[skill]
        for skill in required_skill_map
        if skill in candidate_skill_map
    ]

    missing_skills = [
        skill
        for skill in required_skill_map.values()
        if skill.lower() not in candidate_skill_map
    ]

    total_required = len(required_skills)

    match_score = (
        round((len(matched_skills) / total_required) * 100)
        if total_required > 0
        else 0
    )

    return {
        "match_score": match_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_required_skills": total_required
    }