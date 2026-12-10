import re

from services.skill_extractor import extract_skills

# Transparent completeness score (0-100) with a breakdown.
# The old formula (len(skills) * 10, capped at 100) gave a 7-line resume
# with 11 listed skills a perfect 100 ("Excellent, ready for top
# companies"), which is meaningless. The new score is:
#   skills   up to 40: 5 points per distinct skill, max 8 skills
#   sections up to 40: 10 points each for contact, education,
#                      experience and projects being present
#   detail   up to 20: scaled by word count (longer, more detailed
#                      resumes score higher), capped at 20
# The breakdown is returned so the score can be explained, not just
# trusted.

SECTION_KEYWORDS = {
    "contact": None,  # detected by email/phone/linkedin, not a heading
    "education": [
        "education", "degree", "b.tech", "btech", "bachelor", "master",
        "university", "college", "cgpa", "gpa",
    ],
    "experience": [
        "experience", "work experience", "internship", "intern",
        "employment", "worked at",
    ],
    "projects": ["project", "projects"],
}

DETAIL_TIERS = [
    (300, 20),
    (150, 15),
    (50, 10),
    (1, 5),
]


def _detect_sections(text_lower: str) -> list:
    found = []
    # Contact: an email address, a 10-digit phone number, or a
    # LinkedIn/GitHub handle in the text.
    if (
        re.search(r"\S+@\S+\.\S+", text_lower)
        or re.search(r"\b\d{10}\b", text_lower)
        or "linkedin" in text_lower
        or "github" in text_lower
    ):
        found.append("contact")
    for section, keywords in SECTION_KEYWORDS.items():
        if keywords is None:
            continue
        if any(keyword in text_lower for keyword in keywords):
            found.append(section)
    return found


def _detail_points(word_count: int) -> int:
    for min_words, points in DETAIL_TIERS:
        if word_count >= min_words:
            return points
    return 0


def analyze_resume(text: str) -> dict:
    """Analyze resume text to extract skills and calculate a
    transparent completeness score (0-100) with a breakdown."""
    if not text:
        return {
            "score": 0,
            "skills": [],
            "score_breakdown": {
                "skills": 0,
                "sections": 0,
                "detail": 0,
                "sections_found": [],
            },
        }

    found_skills = extract_skills(text)

    skills_points = min(len(found_skills) * 5, 40)

    text_lower = text.lower()
    sections_found = _detect_sections(text_lower)
    sections_points = len(sections_found) * 10

    word_count = len(text.split())
    detail_points = _detail_points(word_count)

    score = min(skills_points + sections_points + detail_points, 100)

    return {
        "score": score,
        "skills": found_skills,
        "score_breakdown": {
            "skills": skills_points,
            "sections": sections_points,
            "detail": detail_points,
            "sections_found": sections_found,
        },
    }
