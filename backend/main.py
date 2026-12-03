
from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    Depends,
    status,
)
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.auth import router as auth_router
from backend.dependencies import get_current_user

from database.connection import get_db
from database.models import User, Resume, Skill, UserSkill

from resume_parser.parser import extract_text_from_pdf_bytes
from resume_parser.extractor import extract_resume_details


app = FastAPI(
    title="AI Job Recommendation Engine",
    description="AI-powered conversational job recommendation system",
    version="1.0.0"
)

app.include_router(auth_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Job Recommendation Engine!",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/resume/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file type
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported."
        )

    # Read uploaded file
    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty."
        )

    # Extract resume text and details
    try:
        extracted_text = extract_text_from_pdf_bytes(file_bytes)

        if not extracted_text or not extracted_text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No readable text found in PDF."
            )

        resume_details = extract_resume_details(extracted_text)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unable to process this PDF file."
        )

    # Save resume and skills in one transaction
    try:
        new_resume = Resume(
            user_id=current_user.id,
            file_name=file.filename,
            extracted_text=extracted_text
        )

        db.add(new_resume)

        saved_skills = []

        for skill_name in resume_details["skills"]:

            # Find existing skill (case-insensitive)
            skill = (
                db.query(Skill)
                .filter(Skill.name.ilike(skill_name))
                .first()
            )

            # Create skill if it does not exist
            if not skill:
                skill = Skill(name=skill_name)
                db.add(skill)
                db.flush()

            # Check existing user-skill mapping
            existing_user_skill = (
                db.query(UserSkill)
                .filter(
                    UserSkill.user_id == current_user.id,
                    UserSkill.skill_id == skill.id
                )
                .first()
            )

            # Map skill to user if not already mapped
            if not existing_user_skill:
                db.add(
                    UserSkill(
                        user_id=current_user.id,
                        skill_id=skill.id
                    )
                )

            saved_skills.append(skill.name)

        db.commit()
        db.refresh(new_resume)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save resume and skills in database."
        )

    return {
        "message": "Resume uploaded and saved successfully!",
        "resume_id": str(new_resume.id),
        "user_id": str(current_user.id),
        "filename": new_resume.file_name,
        "total_skills_saved": len(saved_skills),
        "saved_skills": saved_skills,
        "resume_details": resume_details
    }


@app.get("/resume/my-resumes")
def get_my_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )

    return {
        "total_resumes": len(resumes),
        "resumes": [
            {
                "id": str(resume.id),
                "file_name": resume.file_name,
                "uploaded_at": resume.uploaded_at
            }
            for resume in resumes
        ]
    }
