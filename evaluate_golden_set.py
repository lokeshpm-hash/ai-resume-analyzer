import json
from pathlib import Path

from app.analyzer import analyze_resume


GOLDEN_FILE = Path("tests/golden_set.json")

SKILL_UNIVERSE = {
    "Python", "SQL", "FastAPI", "REST APIs", "Git", "Pandas",
    "NumPy", "Excel", "Data Visualization", "scikit-learn",
    "Regression", "Classification", "Java", "Spring Boot",
    "PostgreSQL", "NLP", "Tokenization", "Embeddings", "BERT",
    "JavaScript", "React", "HTML", "CSS", "MySQL",
    "Database Design", "LLMs", "Prompt Engineering", "GitHub"
}

JOB_DESCRIPTION = (
    "Evaluate these skills: " + ", ".join(sorted(SKILL_UNIVERSE))
)


def normalize(skills):
    return {skill.strip().lower() for skill in skills}


def evaluate():
    golden_set = json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))

    true_positive = 0
    false_positive = 0
    false_negative = 0
    true_negative = 0

    score_differences = []

    for item in golden_set:
        expected = normalize(item["expected_skills"])

        first_result, _, _ = analyze_resume(
            item["resume"],
            JOB_DESCRIPTION,
            f"golden-{item['id']}-run1"
        )

        second_result, _, _ = analyze_resume(
            item["resume"],
            JOB_DESCRIPTION,
            f"golden-{item['id']}-run2"
        )

        predicted = normalize(first_result.matched_skills)

        universe = normalize(SKILL_UNIVERSE)

        true_positive += len(expected & predicted)
        false_positive += len(predicted - expected)
        false_negative += len(expected - predicted)
        true_negative += len(universe - expected - predicted)

        score_differences.append(
            abs(first_result.score - second_result.score)
        )

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    accuracy = (
        (true_positive + true_negative)
        / (
            true_positive + true_negative
            + false_positive + false_negative
        )
        if true_positive + true_negative
        + false_positive + false_negative else 0
    )

    average_score_difference = (
        sum(score_differences) / len(score_differences)
        if score_differences else 0
    )

    report = {
        "resumes_evaluated": len(golden_set),
        "skill_extraction_precision": round(precision, 4),
        "skill_extraction_recall": round(recall, 4),
        "skill_extraction_accuracy": round(accuracy, 4),
        "average_score_difference": round(average_score_difference, 2)
    }

    print(json.dumps(report, indent=4))

    Path("evaluation_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )


if __name__ == "__main__":
    evaluate()