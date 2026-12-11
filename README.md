# 🚀 CareerPilot AI — AI Resume Analyzer & Job Skill Gap Analysis

**Upload your resume, get an explained score, see your skill gap for 10 job roles, and check how well you match any real job description — with AI career insights on top.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-careerpilot--a.netlify.app-00C7B7?style=for-the-badge&logo=netlify&logoColor=white)](https://careerpilot-a.netlify.app)
[![Backend Tests](https://img.shields.io/badge/Backend%20Tests-8%20passing-brightgreen?style=for-the-badge)](#testing)

![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Gemini-AI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Netlify](https://img.shields.io/badge/Frontend-Netlify-00C7B7?style=for-the-badge&logo=netlify&logoColor=white)
![Render](https://img.shields.io/badge/Backend-Render-46E3B7?style=for-the-badge&logo=render&logoColor=white)

🌐 **Live app:** https://careerpilot-a.netlify.app
⚙️ **Backend API:** https://careerpilot-ai-5-gtc9.onrender.com · interactive docs at [`/docs`](https://careerpilot-ai-5-gtc9.onrender.com/docs)

> The backend runs on a free tier and sleeps when idle — the first analysis can take up to a minute while it wakes up.

---

## Screenshots

![Resume score with breakdown and extracted skills](docs/screenshots/resume-score.png)

| Skill gap analysis for a target role | Job Description Match |
| --- | --- |
| ![Skill gap analysis — matched and missing skills](docs/screenshots/skill-gap.png) | ![JD Match — 86.7% strong match](docs/screenshots/jd-match.png) |

![Cover-letter detection rejects non-resume PDFs](docs/screenshots/cover-letter-check.png)

---

## ✨ Features

- 📄 **Resume upload with real validation** — PDF only, max 5 MB. Non-resume PDFs (essays, assignments, random documents) are rejected instead of being given a fake score, and cover letters are detected and rejected with a clear message: *"This looks like a cover letter, not a resume."*
- 📊 **Explained resume score (0–100)** — not a black box. The score shows its own breakdown: **Skills 40 + Sections 40 + Detail 20**, so you can see exactly what to improve.
- 🛠️ **Skill extraction** — technical skills are extracted from the resume text and shown as chips (19 skills detected on the author's own resume).
- 🎯 **Skill gap analysis for 10 job roles** — Data Analyst, AI/ML Engineer, Software Engineer, Web Developer, Java Developer, Python Developer, Data Scientist, Frontend Developer, Backend Developer and Full Stack Developer. Pick a role to see matched skills, missing skills, a match percentage and targeted learning recommendations.
- 📋 **Job Description Match** — paste any real job description and get a match percentage against *that exact job*, with matched/missing skill chips and a plain-language verdict (strong / good / gaps to close).
- 💼 **Recommended jobs** — roles that best fit your extracted skill profile, each one click away from its skill gap analysis.
- 🤖 **AI Career Insights** — Gemini-powered analysis of strengths, high-impact improvements and interview preparation focus, rendered as clean formatted text.
- 📥 **Downloadable PDF report** — the complete analysis (score, skills, skill gap, learning roadmap) as a PDF.
- 📱 **Responsive UI** — works on phone and desktop.

---

## 🔄 How It Works

1. **Upload** — you upload a resume PDF (max 5 MB).
2. **Validation** — the backend checks the file type and size, extracts the text, then verifies the document actually *is* a resume: cover letters and random PDFs are rejected with a clear reason.
3. **Skill extraction** — technical skills are detected from the text using a curated skill list with alias normalisation (so "JS" and "JavaScript" count as the same skill).
4. **Scoring** — a transparent completeness score: up to 40 for distinct skills, 40 for resume sections present (contact, education, experience, projects), 20 for detail/length.
5. **Skill gap** — your skills are compared against the required skills of a target role; matched, missing and match % are computed deterministically.
6. **JD Match** — skills are extracted from a pasted job description with the *same* extractor and normalisation, then matched against your resume skills.
7. **AI insights** — Gemini reads the resume and returns strengths, improvement advice and interview focus areas, with a graceful fallback if the AI call fails.

---

## 🛠 Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | React 19, Vite, Tailwind CSS, React Icons, React Circular Progressbar, jsPDF |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| PDF parsing | pdfplumber, PyMuPDF |
| AI | Google Gemini (`google-generativeai` / `google-genai`) |
| Deployment | Netlify (frontend), Render (backend) |

---

## 🏗 Architecture

```mermaid
flowchart LR
    U[User] --> FE[React + Vite frontend<br/>Netlify]
    FE -->|REST API| BE[FastAPI backend<br/>Render]
    BE --> VAL[Validation<br/>resume vs cover letter vs random PDF]
    BE --> EXT[Skill extraction<br/>+ alias normalisation]
    BE --> SCR[Scoring + skill gap<br/>+ JD match]
    BE --> GEM[Google Gemini<br/>AI career insights]
    FE --> PDF[PDF report<br/>jsPDF, in browser]
```

The frontend is a single-page React app; all analysis logic lives in small, focused backend service modules (`analyzer`, `skill_extractor`, `role_skills`, `jd_match`, `gemini_service`, `job_recommender`, `feedback`, `pdf_parser`), which keeps each rule testable in isolation.

---

## 💡 Engineering Highlights

### Honest validation instead of fake scores
Early versions would happily score any PDF. Now the upload pipeline rejects documents that are not resumes:
- **Cover letters** pass generic resume checks easily (they mention skills and experience), so they get their own check — phrases like *"Dear Hiring Manager"* or *"I am writing to apply"* never appear in a real resume.
- **Random PDFs** must show at least two resume signals (contact details, education, experience/internship, projects, extracted skills) and a minimum length, or they are rejected.
- File checks cover extension, empty files, the 5 MB limit, scanned/image-only PDFs with no extractable text, and filename sanitisation so a crafted filename cannot escape the uploads folder.

### A score you can explain
The old formula (`skills × 10`, capped at 100) gave a 7-line resume a perfect score. The current score is a transparent completeness model — Skills 40 / Sections 40 / Detail 20 — and the API returns the breakdown so the UI can show *how* the score was made, not just the number.

### JD Match with honest limits
Required skills are extracted from the pasted job description using the same extractor and alias normalisation as resumes, so both sides speak the same language. Matching is keyword-based against the existing skill list: a JD skill outside that list (e.g. Kubernetes, Figma) is not counted — and the UI says so openly instead of pretending full coverage. Input is validated (50–20,000 characters) with friendly error messages.

### Safe rendering of AI text
AI insights come back as markdown. They are rendered with a small zero-dependency renderer that builds React elements for headings, bold text and lists — no `dangerouslySetInnerHTML`, so AI-generated text cannot inject markup into the page.

---

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.10+

### Backend

```bash
cd backend
pip install -r requirements.txt
```

Create `backend/.env` with your Gemini key (name only shown here — never commit real values):

```env
GEMINI_API_KEY=your_key_here
```

Run it:

```bash
uvicorn app:app --reload --port 8000
```

API docs will be at http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend talks to the deployed backend by default. To point it at your local backend, set `VITE_API_URL` in `frontend/.env.local`:

```env
VITE_API_URL=http://localhost:8000
```

---

## 🔌 API Overview

| Endpoint | Method | What it does |
| --- | --- | --- |
| `/` | GET | Health check |
| `/upload` | POST | Upload a resume PDF → validation, score + breakdown, extracted skills, feedback, recommended jobs, initial skill gap, AI insights |
| `/roles` | GET | All 10 job roles and their required skills |
| `/skill-gap` | POST | `{skills, target_role}` → matched/missing skills, match %, recommendations |
| `/jd-match` | POST | `{skills, job_description}` → JD match %, matched/missing skills, verdict, recommendations |

Full interactive documentation: https://careerpilot-ai-5-gtc9.onrender.com/docs

---

## 🧪 Testing

Backend JD-match logic is covered by 8 tests (matched/missing/percentage, alias matching, full match, no-skills error, input validation):

```bash
cd backend
python -m pytest tests/test_jd_match.py
```

---

## 📁 Project Structure

```
CareerPilot-AI/
├── frontend/                  # React + Vite app (Netlify)
│   └── src/
│       ├── App.jsx            # Upload, score, skill gap, JD match, AI insights UI
│       └── data/
├── backend/                   # FastAPI app (Render)
│   ├── app.py                 # App entry + CORS allowlist
│   ├── routes/
│   │   └── resume.py          # /upload /roles /skill-gap /jd-match
│   ├── services/
│   │   ├── analyzer.py        # Scoring + resume/cover-letter validation
│   │   ├── skill_extractor.py # Skill detection from text
│   │   ├── role_skills.py     # 10 roles, requirements, skill gap math
│   │   ├── jd_match.py        # Job description matching
│   │   ├── gemini_service.py  # Gemini AI insights
│   │   ├── job_recommender.py # Recommended roles
│   │   ├── feedback.py        # Score-based feedback
│   │   └── pdf_parser.py      # PDF text extraction
│   └── tests/
│       └── test_jd_match.py   # 8 backend tests
└── docs/
    └── screenshots/           # README screenshots
```

---

## ⚠️ Limitations

- **Keyword-based skill extraction** — skills outside the curated list are not detected or counted, in resumes or job descriptions.
- **The score is a heuristic**, not an ATS guarantee — it measures completeness (skills, sections, detail), not how any specific company's system will rank you.
- **Free-tier backend sleep** — the first request after idle can take up to a minute.
- **No login or history yet** — each analysis is a fresh session; results are not saved.
- **Text-based PDFs only** — scanned/image resumes cannot be read (no OCR yet).

---

## 🗺 Roadmap

- [ ] Login + analysis history
- [ ] Expand the skill list (cloud, DevOps, design tools) for wider JD coverage
- [ ] More job roles and role-specific learning resources
- [ ] OCR support for scanned resumes
- [ ] Resume comparison (before/after improvement tracking)

---

## 👩‍💻 Author

**Ammu Kumari** — full-stack developer building healthcare and AI products.

- GitHub: [@ammu1348](https://github.com/ammu1348)
- Also built: [Swasthgram](https://github.com/ammu1348/Swasthgram) — a live digital healthcare platform with booking, payments, ML symptom checker and maps.

## 📄 License

MIT — see [LICENSE](LICENSE).
