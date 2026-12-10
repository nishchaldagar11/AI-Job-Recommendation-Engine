
import uuid
import json
from datetime import datetime, timedelta, timezone

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    Depends,
    status,
    Query,
)

from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.auth import router as auth_router
from backend.dependencies import get_current_user
from backend.schemas import JobApplicationStatusUpdate

from database.connection import get_db
from database.models import (
    User,
    Resume,
    Skill,
    UserSkill,
    Job,
    JobSkill,
    JobRecommendation,
    SavedJob,
    JobApplication,
)

from ai_engine import analyze_resume, recommend_jobs

from resume_parser.parser import extract_text_from_pdf_bytes
from resume_parser.extractor import extract_resume_details


app = FastAPI(
    title="AI Job Recommendation Engine",
    description="AI-powered conversational job recommendation system",
    version="1.0.0"
)

app.include_router(auth_router)


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Job Recommendation Engine!",
        "status": "Running successfully"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# UPLOAD RESUME
# --------------------------------------------------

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


# --------------------------------------------------
# GET MY RESUMES
# --------------------------------------------------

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


# --------------------------------------------------
# GENERATE JOB RECOMMENDATIONS
# --------------------------------------------------

@app.get("/jobs/recommendations")
def get_job_recommendations(
    top_n: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate top_n
    if top_n < 1 or top_n > 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="top_n must be between 1 and 50."
        )

    # Fetch user's latest resume
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .first()
    )

    if not latest_resume or not latest_resume.extracted_text:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Please upload a resume before requesting recommendations."
        )

    # Analyze resume using shared AI Engine
    candidate_profile = analyze_resume(
        latest_resume.extracted_text
    )

    if not candidate_profile["skills"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No technical skills found in your resume."
        )

    # Fetch active jobs
    active_jobs = (
        db.query(Job)
        .filter(Job.is_active.is_(True))
        .all()
    )

    if not active_jobs:
        return {
            "message": "No active jobs available.",
            "total_recommendations": 0,
            "recommendations": []
        }

    # Prepare jobs for AI Engine
    jobs_data = [
        {
            "id": str(job.id),
            "title": job.title,
            "company": job.company,
            "description": job.description or ""
        }
        for job in active_jobs
    ]

    # Generate top recommendations
    recommendations = recommend_jobs(
        candidate_profile,
        jobs_data,
        top_n=top_n
    )

    # Return without creating an empty batch
    if not recommendations:
        return {
            "message": "No matching job recommendations found.",
            "total_recommendations": 0,
            "recommendations": []
        }

    # Generate a unique batch ID
    batch_id = uuid.uuid4()

    # Prepare recommendation history records
    recommendation_records = []

    for recommendation in recommendations:

        explanation_data = {
            "matched_skills": recommendation["matched_skills"],
            "missing_skills": recommendation["missing_skills"],
            "total_required_skills": recommendation["total_required_skills"]
        }

        recommendation_record = JobRecommendation(
            user_id=current_user.id,
            job_id=uuid.UUID(recommendation["job_id"]),
            resume_id=latest_resume.id,
            batch_id=batch_id,
            match_score=recommendation["match_score"],
            explanation=json.dumps(explanation_data)
        )

        recommendation_records.append(recommendation_record)

    # Save complete batch in one transaction
    try:
        db.add_all(recommendation_records)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save recommendation history."
        )

    # Return recommendations
    return {
        "message": "Job recommendations generated and saved successfully.",
        "batch_id": str(batch_id),
        "resume_id": str(latest_resume.id),
        "candidate_name": candidate_profile["name"],
        "total_candidate_skills": candidate_profile["total_skills"],
        "candidate_skills": candidate_profile["skills"],
        "total_recommendations": len(recommendations),
        "saved_to_history": True,
        "recommendations": recommendations
    }


# --------------------------------------------------
# GET RECOMMENDATION HISTORY
# --------------------------------------------------

@app.get("/jobs/recommendations/history")
def get_recommendation_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Fetch recommendation batches belonging to logged-in user
    batches = (
        db.query(
            JobRecommendation.batch_id,
            JobRecommendation.resume_id,
            Resume.file_name.label("resume_filename"),
            func.min(JobRecommendation.created_at).label("generated_at"),
            func.count(JobRecommendation.id).label("total_recommendations"),
            func.avg(JobRecommendation.match_score).label("average_match_score")
        )
        .join(
            Resume,
            JobRecommendation.resume_id == Resume.id
        )
        .filter(
            JobRecommendation.user_id == current_user.id,
            Resume.user_id == current_user.id
        )
        .group_by(
            JobRecommendation.batch_id,
            JobRecommendation.resume_id,
            Resume.file_name
        )
        .order_by(
            func.min(JobRecommendation.created_at).desc()
        )
        .all()
    )

    history = []

    for batch in batches:
        history.append({
            "batch_id": str(batch.batch_id),
            "resume_id": str(batch.resume_id),
            "resume_filename": batch.resume_filename,
            "generated_at": batch.generated_at,
            "total_recommendations": batch.total_recommendations,
            "average_match_score": round(
                float(batch.average_match_score), 2
            )
        })

    return {
        "total_batches": len(history),
        "history": history
    }


# --------------------------------------------------
# SAVE JOB
# --------------------------------------------------

@app.post("/jobs/{job_id}/save", status_code=status.HTTP_201_CREATED)
def save_job(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check whether job exists
    job = (
        db.query(Job)
        .filter(Job.id == job_id)
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found."
        )

    # Check whether job is already saved by this user
    existing_saved_job = (
        db.query(SavedJob)
        .filter(
            SavedJob.user_id == current_user.id,
            SavedJob.job_id == job_id
        )
        .first()
    )

    if existing_saved_job:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already saved this job."
        )

    # Save job
    try:
        saved_job = SavedJob(
            user_id=current_user.id,
            job_id=job_id
        )

        db.add(saved_job)
        db.commit()
        db.refresh(saved_job)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save job."
        )

    return {
        "message": "Job saved successfully.",
        "saved_job_id": str(saved_job.id),
        "job_id": str(job.id),
        "job_title": job.title,
        "company": job.company
    }


# --------------------------------------------------
# GET MY SAVED JOBS
# --------------------------------------------------

@app.get("/jobs/saved")
def get_saved_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    saved_jobs = (
        db.query(SavedJob, Job)
        .join(
            Job,
            SavedJob.job_id == Job.id
        )
        .filter(
            SavedJob.user_id == current_user.id
        )
        .order_by(
            SavedJob.saved_at.desc()
        )
        .all()
    )

    return {
        "total_saved_jobs": len(saved_jobs),
        "saved_jobs": [
            {
                "saved_job_id": str(saved_job.id),
                "job_id": str(job.id),
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "description": job.description,
                "experience_required": job.experience_required,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
                "saved_at": saved_job.saved_at
            }
            for saved_job, job in saved_jobs
        ]
    }


# --------------------------------------------------
# REMOVE SAVED JOB
# --------------------------------------------------

@app.delete("/jobs/{job_id}/save")
def remove_saved_job(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find saved job belonging to the logged-in user
    saved_job = (
        db.query(SavedJob)
        .filter(
            SavedJob.user_id == current_user.id,
            SavedJob.job_id == job_id
        )
        .first()
    )

    if not saved_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved job not found."
        )

    # Remove saved job
    try:
        db.delete(saved_job)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to remove saved job."
        )

    return {
        "message": "Job removed from saved jobs successfully.",
        "job_id": str(job_id)
    }


# --------------------------------------------------
# SEARCH AND FILTER JOBS
# --------------------------------------------------

@app.get("/jobs/search")
def search_jobs(
    keyword: str = None,
    location: str = None,
    min_salary: int = None,
    max_salary: int = None,
    experience: str = None,
    skill: str = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(
        default="latest",
        pattern="^(latest|oldest|title)$"
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Search only active jobs
    query = db.query(Job).filter(
        Job.is_active.is_(True)
    )

    # Keyword filter: title, company, description
    if keyword:
        search_term = f"%{keyword.strip()}%"

        query = query.filter(
            (Job.title.ilike(search_term)) |
            (Job.company.ilike(search_term)) |
            (Job.description.ilike(search_term))
        )

    # Location filter
    if location:
        query = query.filter(
            Job.location.ilike(f"%{location.strip()}%")
        )

    # Minimum salary filter
    if min_salary is not None:
        query = query.filter(
            Job.salary_max >= min_salary
        )

    # Maximum salary filter
    if max_salary is not None:
        query = query.filter(
            Job.salary_min <= max_salary
        )

    # Experience filter
    if experience:
        query = query.filter(
            Job.experience_required.ilike(
                f"%{experience.strip()}%"
            )
        )

    # Skill filter: search in job description and mapped skills
    if skill:
        skill_term = f"%{skill.strip()}%"

        query = query.filter(
            (
                Job.description.ilike(skill_term)
            ) |
            (
                Job.job_skills.any(
                    JobSkill.skill.has(
                        Skill.name.ilike(skill_term)
                    )
                )
            )
        )

    # Remove duplicate jobs
    query = query.distinct()

    # Total matching jobs before pagination
    total_jobs = query.count()

    # Sorting
    if sort_by == "latest":
        query = query.order_by(Job.created_at.desc())

    elif sort_by == "oldest":
        query = query.order_by(Job.created_at.asc())

    elif sort_by == "title":
        query = query.order_by(Job.title.asc())

    # Pagination
    offset = (page - 1) * limit

    jobs = query.offset(offset).limit(limit).all()

    return {
        "total_jobs": total_jobs,
        "page": page,
        "limit": limit,
        "total_pages": (total_jobs + limit - 1) // limit,
        "filters": {
            "keyword": keyword,
            "location": location,
            "min_salary": min_salary,
            "max_salary": max_salary,
            "experience": experience,
            "skill": skill,
            "sort_by": sort_by
        },
        "jobs": [
            {
                "job_id": str(job.id),
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "description": job.description,
                "experience_required": job.experience_required,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
                "created_at": job.created_at
            }
            for job in jobs
        ]
    }



# --------------------------------------------------
# JOB APPLICATION ANALYTICS
# --------------------------------------------------

@app.get("/jobs/applications/analytics")
def get_application_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Restrict every calculation to the authenticated user's applications.
    base_query = db.query(JobApplication).filter(
        JobApplication.user_id == current_user.id
    )

    total_applications = base_query.count()

    # Include known statuses even when their count is zero.
    status_breakdown = {
        "Applied": 0,
        "Shortlisted": 0,
        "Interview": 0,
        "Rejected": 0,
        "Selected": 0
    }

    status_rows = (
        db.query(
            JobApplication.status,
            func.count(JobApplication.id)
        )
        .filter(JobApplication.user_id == current_user.id)
        .group_by(JobApplication.status)
        .all()
    )

    for application_status, count in status_rows:
        status_breakdown[application_status] = count

    selected_count = status_breakdown.get("Selected", 0)
    interview_count = status_breakdown.get("Interview", 0)

    selection_rate = (
        round((selected_count / total_applications) * 100, 2)
        if total_applications else 0.0
    )

    interview_rate = (
        round((interview_count / total_applications) * 100, 2)
        if total_applications else 0.0
    )

    # Return monthly application counts for the last 180 days.
    six_months_ago = datetime.now(timezone.utc) - timedelta(days=180)

    month_expression = func.date_trunc(
        "month",
        JobApplication.applied_at
    )

    monthly_rows = (
        db.query(
            month_expression.label("month"),
            func.count(JobApplication.id).label("total")
        )
        .filter(
            JobApplication.user_id == current_user.id,
            JobApplication.applied_at >= six_months_ago
        )
        .group_by(month_expression)
        .order_by(month_expression)
        .all()
    )

    monthly_activity = [
        {
            "month": row.month.strftime("%Y-%m"),
            "applications": row.total
        }
        for row in monthly_rows
    ]

    return {
        "total_applications": total_applications,
        "status_breakdown": status_breakdown,
        "selection_rate_percent": selection_rate,
        "interview_rate_percent": interview_rate,
        "monthly_activity_last_180_days": monthly_activity
    }


# --------------------------------------------------
# GET MY JOB APPLICATIONS
# --------------------------------------------------

@app.get("/jobs/applications")
def get_my_applications(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Fetch only applications belonging to the logged-in user.
    query = (
        db.query(JobApplication, Job)
        .join(Job, JobApplication.job_id == Job.id)
        .filter(JobApplication.user_id == current_user.id)
    )

    total_applications = query.count()

    # Show the newest applications first.
    applications = (
        query
        .order_by(JobApplication.applied_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "total_applications": total_applications,
        "page": page,
        "limit": limit,
        "total_pages": (total_applications + limit - 1) // limit,
        "applications": [
            {
                "application_id": str(application.id),
                "job_id": str(job.id),
                "job_title": job.title,
                "company": job.company,
                "location": job.location,
                "status": application.status,
                "applied_at": application.applied_at,
                "updated_at": application.updated_at
            }
            for application, job in applications
        ]
    }




# --------------------------------------------------
# UPDATE JOB APPLICATION STATUS
# --------------------------------------------------

@app.patch("/jobs/applications/{application_id}")
def update_application_status(
    application_id: uuid.UUID,
    payload: JobApplicationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find only an application owned by the logged-in user.
    application = (
        db.query(JobApplication)
        .filter(
            JobApplication.id == application_id,
            JobApplication.user_id == current_user.id
        )
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found."
        )

    try:
        application.status = payload.status
        db.commit()
        db.refresh(application)

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update job application status."
        )

    job = db.query(Job).filter(Job.id == application.job_id).first()

    return {
        "message": "Job application status updated successfully.",
        "application": {
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "job_title": job.title if job else None,
            "company": job.company if job else None,
            "status": application.status,
            "applied_at": application.applied_at,
            "updated_at": application.updated_at
        }
    }



# --------------------------------------------------
# APPLY FOR A JOB
# --------------------------------------------------

@app.post("/jobs/{job_id}/apply", status_code=status.HTTP_201_CREATED)
def apply_for_job(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check whether the job exists and is active
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.is_active.is_(True)
        )
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active job not found."
        )

    # Check whether the user has already applied
    existing_application = (
        db.query(JobApplication)
        .filter(
            JobApplication.user_id == current_user.id,
            JobApplication.job_id == job_id
        )
        .first()
    )

    if existing_application:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied for this job."
        )

    # Create and save the application
    try:
        application = JobApplication(
            user_id=current_user.id,
            job_id=job_id,
            status="Applied"
        )

        db.add(application)
        db.commit()
        db.refresh(application)

    except IntegrityError:
        # The database unique constraint also protects against
        # duplicate applications submitted at the same time.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied for this job."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to submit job application."
        )

    return {
        "message": "Job application submitted successfully.",
        "application": {
            "application_id": str(application.id),
            "job_id": str(job.id),
            "job_title": job.title,
            "company": job.company,
            "status": application.status,
            "applied_at": application.applied_at
        }
    }


@app.get("/jobs/{job_id}")
def get_job_details(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID
    try:
        job_uuid = uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job ID format"
        )

    # Fetch active job
    job = db.query(Job).filter(
        Job.id == job_uuid,
        Job.is_active.is_(True)
    ).first()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    # Fetch required skills
    skills = (
        db.query(
            Skill.name,
            JobSkill.is_required
        )
        .join(JobSkill, JobSkill.skill_id == Skill.id)
        .filter(JobSkill.job_id == job.id)
        .all()
    )

    return {
        "job_id": str(job.id),
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "description": job.description,
        "experience_required": job.experience_required,
        "salary_min": job.salary_min,
        "salary_max": job.salary_max,
        "skills": [
            {
                "name": skill.name,
                "is_required": skill.is_required
            }
            for skill in skills
        ],
        "created_at": job.created_at
    }