"""Tests for the JD match service.

Run from the backend folder:
    python -m pytest tests/test_jd_match.py -v
or without pytest:
    python tests/test_jd_match.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.jd_match import match_job_description, validate_job_description

JAVA_JD = (
    "We are hiring a Java Developer. Required skills: Core Java, "
    "Spring Boot, SQL, REST API development, Git and strong OOP "
    "concepts. Experience with databases is a plus."
)


def test_matched_missing_and_percent():
    result = match_job_description(["Java", "SQL", "Git"], JAVA_JD)
    assert result["status"] == "success"
    assert "Java" in result["matched_skills"]
    assert "SQL" in result["matched_skills"]
    assert "Spring Boot" in result["missing_skills"]
    assert "OOP" in result["missing_skills"]
    total = len(result["required_skills"])
    assert len(result["matched_skills"]) + len(result["missing_skills"]) == total
    expected = round(len(result["matched_skills"]) / total * 100, 1)
    assert float(result["match_percentage"]) == expected
    assert result["verdict"]


def test_aliases_match():
    jd = (
        "Frontend role requiring JS, React.js, HTML5, CSS3 and "
        "responsive design for modern web applications."
    )
    result = match_job_description(["JavaScript", "React", "HTML", "CSS"], jd)
    assert result["status"] == "success"
    assert "JavaScript" in result["matched_skills"]
    assert "React" in result["matched_skills"]
    assert "Responsive Design" in result["missing_skills"]


def test_full_match():
    jd = (
        "Python developer with FastAPI, SQL and Git experience "
        "building REST APIs for production systems."
    )
    result = match_job_description(
        ["Python", "FastAPI", "SQL", "Git", "REST API"], jd
    )
    assert result["status"] == "success"
    assert result["missing_skills"] == []
    assert float(result["match_percentage"]) == 100.0


def test_no_recognisable_skills():
    jd = (
        "We need a friendly person with great communication, teamwork "
        "and a positive attitude to join our growing office team."
    )
    result = match_job_description(["Python"], jd)
    assert result["status"] == "error"
    assert "No recognisable skills" in result["message"]


def test_validation_too_short():
    assert validate_job_description("Java job") is not None
    result = match_job_description(["Java"], "Java job")
    assert result["status"] == "error"


def test_validation_too_long():
    assert validate_job_description("Java " * 5000) is not None


def test_validation_ok():
    assert validate_job_description(JAVA_JD) is None


def test_resume_text_adds_skills():
    result = match_job_description(
        [], JAVA_JD, resume_text="Built Java and Spring Boot services with SQL."
    )
    assert result["status"] == "success"
    assert "Java" in result["matched_skills"]
    assert "Spring Boot" in result["matched_skills"]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"[OK] {test.__name__}")
    print(f"All {len(tests)} JD match tests passed.")
