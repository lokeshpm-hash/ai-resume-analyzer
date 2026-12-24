from pathlib import Path
import logging
import uuid

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)

from app.analyzer import (
    analyze_resume,
    ResumeTooLongError,
    LLMTimeoutError,
    LLMRateLimitError,
    LLMResponseError
)

from app.resume_reader import read_resume


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Resume Analyzer",
    description="Analyze resumes against job descriptions using Gemini",
    version="2.0.0"
)

MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Resume Analyzer API",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/analyze")
async def analyze(
    job_description: str = Form(...),
    resume_file: UploadFile | None = File(None),
    resume_text: str | None = Form(None)
):
    request_id = str(uuid.uuid4())

    logger.info(
        "Request started. Request ID: %s",
        request_id
    )

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    if resume_file and resume_file.filename == "string":
        resume_file = None

    if resume_file and resume_text and resume_text.strip().lower() == "string":
        resume_text = None

    if resume_file and resume_text and resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Provide either a resume file or resume text."
        )

    if not resume_file and not (resume_text and resume_text.strip()):
        raise HTTPException(
            status_code=400,
            detail="Upload a resume file or provide resume text."
        )

    if resume_file:
        filename = Path(resume_file.filename or "").name
        extension = Path(filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail="Only PDF and TXT files are supported."
            )

        try:
            file_content = await resume_file.read(MAX_FILE_SIZE + 1)

            if len(file_content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="File size must not exceed 5 MB."
                )

            if not file_content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty."
                )

            if extension == ".pdf" and not file_content.startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid PDF file."
                )

            resume_text = read_resume(file_content, filename)

        except HTTPException:
            raise
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="TXT file must use UTF-8 encoding."
            )
        except Exception:
            logger.exception(
                "Resume reading failed. Request ID: %s",
                request_id
            )
            raise HTTPException(
                status_code=400,
                detail="Unable to read the uploaded resume."
            )
        finally:
            await resume_file.close()

    if not resume_text or not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume content is empty."
        )

    try:
        result, token_usage, estimated_cost = analyze_resume(
            resume_text,
            job_description,
            request_id
        )

        logger.info(
            "Request completed successfully. Request ID: %s",
            request_id
        )

        return {
            **result.model_dump(),
            "token_usage": token_usage,
            "estimated_cost": estimated_cost,
            "request_id": request_id
        }

    except ResumeTooLongError as error:
        raise HTTPException(
            status_code=413,
            detail=str(error)
        )

    except LLMTimeoutError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except LLMRateLimitError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except LLMResponseError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    except Exception:
        logger.exception(
            "Unexpected error. Request ID: %s",
            request_id
        )
        raise HTTPException(
            status_code=502,
            detail=f"Resume analysis failed. Request ID: {request_id}"
        )