from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.schemas import ResumeAnalysis


client = TestClient(app)

JOB_DESCRIPTION = """
Junior Python Developer.
Required skills: Python, SQL, FastAPI, REST APIs, Git.
"""

VALID_RESULT = ResumeAnalysis(
    candidate_name="Test Candidate",
    score=85,
    matched_skills=["Python", "SQL", "FastAPI"],
    missing_skills=["Git"],
    reasoning="The resume supports Python, SQL and FastAPI."
)


@patch("app.main.analyze_resume")
def test_success(mock_analyze):
    mock_analyze.return_value = (
        VALID_RESULT,
        {
            "input_tokens": 100,
            "output_tokens": 50,
            "total_tokens": 150
        },
        0.001
    )

    response = client.post(
        "/analyze",
        data={"job_description": JOB_DESCRIPTION},
        files={
            "resume_file": (
                "resume.txt",
                b"Python SQL FastAPI",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["score"] == 85
    assert "request_id" in response.json()


def test_empty_file():
    response = client.post(
        "/analyze",
        data={"job_description": JOB_DESCRIPTION},
        files={
            "resume_file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


def test_wrong_file_type():
    response = client.post(
        "/analyze",
        data={"job_description": JOB_DESCRIPTION},
        files={
            "resume_file": (
                "resume.docx",
                b"test content",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 415
    assert response.json()["detail"] == "Only PDF and TXT files are supported."