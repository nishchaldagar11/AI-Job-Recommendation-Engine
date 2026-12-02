
from fastapi import FastAPI, UploadFile, File, HTTPException
from backend.auth import router as auth_router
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


@app.post("/resume/upload")
async def upload_resume(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    try:
        extracted_text = extract_text_from_pdf_bytes(file_bytes)

        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail="No readable text found in PDF."
            )

        resume_details = extract_resume_details(extracted_text)

        return {
            "message": "Resume processed successfully!",
            "filename": file.filename,
            "resume_details": resume_details
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Unable to process this PDF file."
        )
