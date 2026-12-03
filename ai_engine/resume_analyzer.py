from resume_parser.extractor import extract_resume_details
from ai_engine.skill_extractor import extract_skills


def analyze_resume(resume_text: str) -> dict:
    """
    Analyze resume text and return a structured profile.
    """

    if not resume_text or not isinstance(resume_text, str):
        return {
            "name": None,
            "email": None,
            "phone": None,
            "skills": [],
            "total_skills": 0
        }

    # Extract basic resume details
    details = extract_resume_details(resume_text)

    # Use shared skill extraction engine
    skills = extract_skills(resume_text)

    return {
        "name": details.get("name"),
        "email": details.get("email"),
        "phone": details.get("phone"),
        "skills": skills,
        "total_skills": len(skills)
    }