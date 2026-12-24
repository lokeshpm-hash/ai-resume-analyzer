# AI Resume Analyzer

An AI-powered Resume Analyzer API built using Python, FastAPI, and Google Gemini. It compares a candidate's resume with a job description and returns matched skills, missing skills, a compatibility score, and reasoning.

## Features

- Upload PDF or TXT resumes.
- Analyze resume content against a job description.
- Extract matched and missing skills.
- Generate a compatibility score from 0 to 100.
- Provide AI-generated reasoning.
- Track token usage and estimated API cost.
- Validate uploaded files and handle API errors.

## Technology Stack

- Python
- FastAPI
- Google Gemini API
- PyMuPDF
- Pydantic
- Pytest
- HTTPX

## Project Architecture

```text
Day5/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── analyzer.py
│   └── resume_reader.py
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_analyzer.py
│   └── golden_set.json
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── evaluate_golden_set.py
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Day5
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
INPUT_PRICE_PER_MILLION=0.30
OUTPUT_PRICE_PER_MILLION=2.50
```

Never commit your actual `.env` file or API key.

## Run the API

```bash
python -m uvicorn app.main:app --reload
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## Example API Request

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "job_description=Python developer with SQL and FastAPI skills" \
  -F "resume_file=@resume.pdf"
```

## Example API Response

```json
{
  "candidate_name": "Test Candidate",
  "score": 85,
  "matched_skills": [
    "Python",
    "SQL",
    "FastAPI"
  ],
  "missing_skills": [
    "Git"
  ],
  "reasoning": "The resume demonstrates Python, SQL and FastAPI experience. Git experience was not clearly identified.",
  "token_usage": {
    "input_tokens": 100,
    "output_tokens": 50,
    "total_tokens": 150
  },
  "estimated_cost": 0.000155,
  "request_id": "example-request-id"
}
```

*The response above is illustrative, not a measured result.*

## Run Tests

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest --cov=app --cov-report=term-missing --cov-report=html
```

Open the coverage report:

```text
htmlcov/index.html
```

## Golden Set Evaluation

Run the evaluation:

```bash
python evaluate_golden_set.py
```

The evaluation compares extracted skills with expected skills across eight sample resumes and reports extraction metrics and score differences.

## Limitations

- AI-generated scores are estimates, not guaranteed hiring outcomes.
- Resume formatting and wording can affect extraction.
- Skills may be missed or incorrectly identified.
- PDF files containing scanned images may require OCR.
- Results depend on Gemini API availability and quotas.
- Estimated API cost depends on configured pricing values.
- Human review is necessary before making hiring decisions.

## Fairness and Responsible Use

This application is designed to evaluate job-related skills rather than personal characteristics.

It should not make automated hiring decisions. Recruiters should review the original resume and verify extracted information.

The system may still produce inaccurate or biased results. Regular testing, prompt improvements, consistent evaluation criteria, and human oversight are important.

## Author

## Future Improvements

- Add OCR support for scanned PDF resumes.
- Improve skill extraction accuracy.
- Add a frontend dashboard.
- Support multiple resume formats.
- Add detailed candidate comparison.

Developed as a Python and AI project using FastAPI and Google Gemini.
