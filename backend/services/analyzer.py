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


COVER_LETTER_PHRASES = [
    "dear hiring manager",
    "dear sir",
    "dear madam",
    "dear recruiter",
    "i am writing to apply",
    "i am applying for",
    "i am excited to apply",
    "i would love to join",
    "thank you for your consideration",
    "thank you for considering",
    "i look forward to hearing",
    "please consider my application",
    "enclosed please find",
    "sincerely,",
    "yours sincerely",
    "yours faithfully",
]


def is_cover_letter(text: str) -> bool:
    """A cover letter is prose addressed to a recruiter, not a resume.

    Cover letters pass the generic resume check easily (they contain
    contact details, skills and experience words), so they need their
    own check: phrases like "Dear Hiring Manager" or "I am writing to
    apply" never appear in a real resume.
    """
    if not text:
        return False
    text_lower = text.lower()
    return any(phrase in text_lower for phrase in COVER_LETTER_PHRASES)


def looks_like_resume(text: str, skills: list) -> bool:
    """Check whether the extracted text actually looks like a resume.

    A random PDF (an essay, a book chapter, an assignment) can contain
    readable text and even a few skill words, so text extraction alone
    is not enough. Count resume signals and require at least two:
    contact details, education, experience/internship, projects, and
    at least two extracted skills. Very short texts are never resumes.
    """
    if not text or len(text.split()) < 30:
        return False
    text_lower = text.lower()
    signals = 0
    # Contact: email, phone, LinkedIn/GitHub
    if (
        re.search(r"\S+@\S+\.\S+", text_lower)
        or re.search(r"\b\d{10}\b", text_lower)
        or "linkedin" in text_lower
        or "github" in text_lower
    ):
        signals += 1
    if any(k in text_lower for k in SECTION_KEYWORDS["education"]):
        signals += 1
    if any(k in text_lower for k in SECTION_KEYWORDS["experience"]):
        signals += 1
    if "project" in text_lower:
        signals += 1
    if len(skills) >= 2:
        signals += 1
    return signals >= 2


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
