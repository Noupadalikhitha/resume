# AI Resume Screening & Candidate Ranking System

Production-ready Applicant Tracking System (ATS) with AI-powered resume parsing, semantic candidate matching, ranking, and interview question generation.

![Tech Stack](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react)
![Django](https://img.shields.io/badge/Django-5-092E20?style=flat&logo=django)
![MongoDB](https://img.shields.io/badge/MongoDB-7-47A248?style=flat&logo=mongodb)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python)

## Features

- **Authentication** — Register, login, JWT refresh, forgot/reset password, profile management (HR, Recruiter, Admin roles)
- **Job Management** — Create, edit, delete, archive jobs with full metadata
- **Resume Upload** — PDF/DOCX drag & drop, bulk upload, file validation
- **AI Resume Parsing** — Extract name, contact, skills, experience, education, projects, certifications
- **Skill Extraction** — spaCy NLP + predefined skill dictionaries (200+ skills across 10 categories)
- **AI Matching** — Semantic similarity (Sentence Transformers), skill/experience/education/project scoring
- **Candidate Ranking** — Auto-rank by match score, experience, skills, upload date
- **ATS Compatibility Score** — Formatting, keywords, readability, completeness with improvement suggestions
- **Interview Question Generator** — Easy/Medium/Hard questions based on resume + job description
- **Analytics Dashboard** — Hiring funnel, skill distribution, pipeline charts, department trends
- **HR Chatbot** — Natural language queries ("Show top Python developers")
- **Semantic Search** — FAISS-powered search across all resumes

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, React Router, Axios, Recharts, Framer Motion |
| Backend | Django 5, Django REST Framework, JWT, MongoEngine, Celery, Redis |
| AI/NLP | Sentence Transformers (all-MiniLM-L6-v2), spaCy, FAISS, scikit-learn, PyMuPDF, python-docx |
| Database | MongoDB |
| DevOps | Docker, Docker Compose, GitHub Actions |

## Quick Start (Docker)

```bash
# Clone and start all services
git clone <repo-url>
cd resume
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/api/docs/ |

### Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@resumescreening.com | Admin@123 |
| HR | hr@resumescreening.com | HR@123456 |

## Local Development

### Prerequisites

- Python 3.12+
- Node.js 20+
- MongoDB 7+
- Redis (optional, for Celery)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

cp .env.example .env
# Edit .env with your MongoDB URI

python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/refresh` | Refresh JWT token |
| POST | `/api/auth/forgot-password` | Request password reset |
| POST | `/api/auth/reset-password` | Reset password |
| GET/PUT | `/api/auth/profile` | Profile management |

### Jobs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/jobs/` | List/create jobs |
| GET/PUT/DELETE | `/api/jobs/{id}` | Job CRUD |
| POST | `/api/jobs/{id}/archive` | Archive/restore job |

### Candidates
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/resume/upload` | Upload resume(s) |
| GET | `/api/candidates` | List candidates (filter, sort, paginate) |
| GET/PATCH | `/api/candidate/{id}` | Candidate details |
| POST | `/api/match` | Run AI matching |

### Analytics & AI
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard` | Dashboard stats + charts |
| GET | `/api/analytics` | Detailed analytics |
| POST | `/api/interview/questions` | Generate interview questions |
| POST | `/api/resume/improve` | ATS score + suggestions |
| POST | `/api/job/match` | Rank all candidates for a job |
| POST | `/api/search/semantic` | Semantic resume search |
| POST | `/api/chatbot` | HR assistant chatbot |

## ML Pipeline

```
Resume → Text Extraction → Cleaning → Tokenization → NER → Skill Extraction
  → Sentence Embeddings → Cosine Similarity → Candidate Ranking → Recommendation
```

## Project Structure

```
resume/
├── backend/
│   ├── accounts/          # Auth, JWT, user management
│   ├── jobs/              # Job CRUD
│   ├── candidates/        # Resume upload, parsing, matching
│   ├── analytics/         # Dashboard & analytics
│   ├── ai/                # NLP pipeline, matching engine, ATS scorer
│   └── core/              # Django settings, MongoDB, pagination
├── frontend/
│   ├── src/
│   │   ├── components/    # UI, charts, layout
│   │   ├── pages/         # All application pages
│   │   ├── services/      # API client
│   │   ├── context/       # Auth & theme providers
│   │   └── types/         # TypeScript interfaces
│   └── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## Environment Variables

### Backend (`backend/.env`)
```
SECRET_KEY=your-secret-key
DEBUG=True
MONGODB_URI=mongodb://localhost:27017/resume_screening
CORS_ALLOWED_ORIGINS=http://localhost:5173
REDIS_URL=redis://localhost:6379/0
FRONTEND_URL=http://localhost:5173
```

### Frontend
```
VITE_API_URL=http://localhost:8000
```

## License

MIT — Built for Software Engineering / ML Engineering portfolios.
