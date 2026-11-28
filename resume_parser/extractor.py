
import re


def extract_email(text: str):
    match = re.search(
        r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
        text
    )
    return match.group(0) if match else None


def extract_phone(text: str):
    match = re.search(
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
        text
    )
    return match.group(0) if match else None


def extract_name(text: str):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0] if lines else None


def extract_skills(text: str):
    known_skills = [
        "Python", "Java", "SQL", "TypeScript",
        "FastAPI", "Spring Boot", "React",
        "PostgreSQL", "MySQL", "Oracle Database",
        "Pandas", "NumPy", "Scikit-learn",
        "TensorFlow", "Keras", "PyTorch",
        "Power BI", "Tableau", "Docker",
        "Git", "GitHub", "REST APIs",
        "Generative AI", "LLMs", "RAG",
        "NLP", "Embeddings", "AI Agents",
        "Machine Learning", "ONNX"
    ]

    text_lower = text.lower()

    return [
        skill for skill in known_skills
        if skill.lower() in text_lower
    ]


def extract_resume_details(text: str):
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text)
    }
