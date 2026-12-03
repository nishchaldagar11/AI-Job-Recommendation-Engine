import re


KNOWN_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript",
    "SQL", "C++", "C#", "Go", "Rust",
    "FastAPI", "Django", "Flask", "Spring Boot",
    "React", "Node.js", "Express", "MongoDB",
    "PostgreSQL", "MySQL", "Oracle Database",
    "Pandas", "NumPy", "Matplotlib", "Scikit-learn",
    "TensorFlow", "Keras", "PyTorch",
    "Power BI", "Tableau", "Docker", "Kubernetes",
    "Git", "GitHub", "AWS", "Azure", "GCP",
    "Machine Learning", "Deep Learning",
    "Generative AI", "LLMs", "RAG", "NLP",
    "Embeddings", "AI Agents", "REST APIs"
]


def extract_skills(text: str) -> list[str]:
    """
    Extract known technical skills from resume text.
    """

    if not text or not isinstance(text, str):
        return []

    extracted_skills = []

    for skill in KNOWN_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            extracted_skills.append(skill)

    return extracted_skills