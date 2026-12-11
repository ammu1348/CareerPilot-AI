"""Job Description (JD) match: how well a resume fits one specific job.

The required skills are extracted from the pasted job description with
the same skill extractor used for resumes, and both sides are passed
through the same normalisation, so "JS" in a JD matches "JavaScript"
on a resume. Matching is keyword-based against the existing skill
list: a JD skill that is not in that list (e.g. Kubernetes, Figma)
will not be counted, which the UI states honestly.
"""

from services.role_skills import normalize_skill_list, SKILL_RECOMMENDATIONS
from services.skill_extractor import extract_skills

MIN_JD_LENGTH = 50
MAX_JD_LENGTH = 20000


def validate_job_description(job_description: str):
    """Return an error message string, or None if the JD is usable."""
    text = (job_description or "").strip()
    if len(text) < MIN_JD_LENGTH:
        return (
            "This job description is too short. Paste the full job "
            "description, including the required skills section."
        )
    if len(text) > MAX_JD_LENGTH:
        return (
            "This job description is too long. Paste only the job "
            "description text (under 20,000 characters)."
        )
    return None


def _verdict(match_percentage: float) -> str:
    if match_percentage >= 80:
        return "Strong match — your resume covers most of what this job asks for."
    if match_percentage >= 50:
        return "Good match — you cover over half the required skills; close the gaps below to stand out."
    return "This job asks for several skills your resume does not show yet — see the missing skills below."


def match_job_description(resume_skills: list, job_description: str,
                          resume_text: str = None) -> dict:
    """Compare extracted resume skills against skills required by a JD.

    Returns {"status": "error", "message": ...} for an unusable JD, or
    {"status": "success", required_skills, matched_skills,
     missing_skills, match_percentage, verdict, recommendations}.
    """
    error = validate_job_description(job_description)
    if error:
        return {"status": "error", "message": error}

    required_skills = extract_skills(job_description)
    if not required_skills:
        return {
            "status": "error",
            "message": (
                "No recognisable skills found in this job description. "
                "Paste the full JD including required skills."
            ),
        }

    skills = list(resume_skills or [])
    if resume_text:
        # Optional: pick up any skills the caller did not already send.
        skills.extend(extract_skills(resume_text))
    normalized_resume = normalize_skill_list(skills)

    matched_skills = [s for s in required_skills if s in normalized_resume]
    missing_skills = [s for s in required_skills if s not in normalized_resume]

    match_percentage = round((len(matched_skills) / len(required_skills)) * 100, 1)
    if float(match_percentage).is_integer():
        match_percentage = int(match_percentage)

    recommendations = [
        SKILL_RECOMMENDATIONS.get(
            skill, f"Learn and build hands-on projects with {skill}."
        )
        for skill in missing_skills
    ]
    if not recommendations:
        recommendations.append(
            "You match every recognised skill in this job description. "
            "Tailor your resume bullets to this JD and apply with confidence."
        )

    return {
        "status": "success",
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
        "verdict": _verdict(match_percentage),
        "recommendations": recommendations,
    }
