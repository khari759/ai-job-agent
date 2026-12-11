# CareerPilot – AI Job Hunting Agent

**Personal AI-powered job hunting and recommendation platform**

CareerPilot is a full-stack application designed to simplify job discovery and help candidates identify relevant opportunities based on their skills, experience, resume, and job preferences.

The platform collects job listings from supported job sources, evaluates candidate-job compatibility, and uses AI to generate recommendations that help candidates make informed application decisions.

> **Project status:** Active development

---

## Features

### 1. Job Discovery
- Discover job opportunities from supported job platforms.
- Integrate with company career portals.
- Support multiple job sources.
- Filter opportunities based on target roles and locations.
- Exclude expired and inactive job listings.

### 2. AI-Powered Job Matching
- Match job descriptions against candidate skills.
- Evaluate experience requirements.
- Identify matched and missing skills.
- Calculate a weighted job match percentage.
- Generate AI-powered recommendations.
- Provide a detailed match score breakdown.

### 3. Personalized Job Preferences
- Python Developer
- React Developer
- Full Stack Developer
- Preferred location: Hyderabad and Remote (India eligible).
- Candidate experience: 4 years.

### 4. Job Recommendation Dashboard
- View recommended opportunities.
- Display match percentages and categories.
- Search jobs by title, company, location, and skills.
- Save interesting job opportunities.
- View matched skills.

### 5. Resume Management
- Resume upload and processing foundation.
- Resume parsing using Python libraries.
- Resume-based candidate skill extraction.

### 6. Background Processing
- Redis-based task processing.
- Celery integration for asynchronous jobs.
- Scheduled job discovery workflows.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI | Tailwind CSS, Lucide React |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| AI Integration | Google Gemini API |
| Background Tasks | Celery |
| Message Broker | Redis |
| Resume Processing | PyMuPDF, python-docx |
| HTTP Client | Axios |
| Browser Automation | Playwright |
| Version Control | Git, GitHub |

---

## Architecture

```text
                    CareerPilot
                         |
             +-----------+-----------+
             |                       |
         Frontend                 Backend
             |                       |
       React + Vite              FastAPI
             |                       |
          Axios              REST API Routes
             |                       |
             |              +--------+--------+
             |              |        |        |
             |           Services  AI Logic  Tasks
             |              |        |        |
             |              +--------+--------+
             |                       |
             |                PostgreSQL
             |                       |
             |                SQLAlchemy
             |                       |
             |                Redis + Celery
             |                       |
             +-----------------------+
```

### Job Matching Workflow

1. Candidate uploads a resume.
2. Resume processing extracts candidate information and skills.
3. Job discovery services collect supported job listings.
4. The matching engine evaluates job requirements against the candidate profile.
5. A weighted score is calculated.
6. AI generates an explanation and recommendation.
7. Results are stored and displayed on the dashboard.

### Matching Score Calculation

The current deterministic matching baseline uses the following weights:

| Matching Criteria | Weight |
|---|---:|
| Core Technical Skills | 40% |
| Experience | 30% |
| Specialized Technologies | 20% |
| Role Alignment | 10% |
| **Total** | **100%** |

AI-generated explanations supplement the deterministic score rather than replacing it.

---

## Project Structure

```text
ai-job-agent/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── jobs.py
│   │   │       ├── resumes.py
│   │   │       ├── matches.py
│   │   │       └── discovery.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   ├── celery_app.py
│   │   │   └── init_db.py
│   │   │
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── tasks/
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   │   ├── dashboard/
│   │   │   ├── jobs/
│   │   │   └── layout/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   │
│   ├── package.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

Install the following:

- Python 3.12+
- Node.js 22+
- PostgreSQL 14+
- Redis 6+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/khari759/ai-job-agent.git

cd ai-job-agent
```

### 2. Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment file:

```bash
cp .env.example .env
```

Configure your environment variables:

```env
APP_NAME=AI Job Hunting Agent
APP_ENV=development
DEBUG=True

DATABASE_URL=postgresql://username:password@localhost:5432/ai_job_agent

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model

REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

Create and configure the PostgreSQL database before starting the application.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create the environment file:

```bash
cp .env.example .env
```

Configure:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

---

## API Endpoints

### Job Recommendations

**GET** `/api/jobs/recommended`

Query parameters:

| Parameter | Description |
|---|---|
| user_id | Candidate user ID |
| resume_id | Resume ID |
| min_match | Minimum match percentage |
| skip | Pagination offset |
| limit | Maximum results |

Example:

```http
GET /api/jobs/recommended?user_id=1&resume_id=2&min_match=65&skip=0&limit=20
```

The response includes:

- Total matching jobs
- Job details
- Match percentage and category
- Matched and missing skills
- Required and candidate experience
- Experience gap
- Score breakdown
- AI-generated recommendation
- Job location type

Additional API route groups:

- `/api/jobs`
- `/api/resumes`
- `/api/matches`
- `/api/discovery`

Refer to Swagger documentation for available operations and request schemas.

---

## Security

- Keep API keys and database credentials in backend environment variables.
- Never commit `.env` files.
- Configure CORS for trusted frontend origins.
- Validate user input and API requests.
- Keep authentication and authorization separate from job-matching logic.
- Require candidate approval before submitting job applications.
- Respect external job platform terms and access restrictions.

---

## Development Roadmap

- [x] Backend project setup with FastAPI.
- [x] PostgreSQL database integration.
- [x] Job discovery service foundation.
- [x] Deterministic job matching engine.
- [x] AI-powered recommendation explanations.
- [x] Job recommendation API.
- [x] React and TypeScript frontend.
- [x] Dashboard component architecture.
- [x] Axios integration with FastAPI.
- [x] Live job recommendation display.
- [ ] User authentication and authorization.
- [ ] Dynamic candidate profile management.
- [ ] Resume upload and management UI.
- [ ] Advanced job search filters.
- [ ] Job details and application tracking.
- [ ] Email notifications.
- [ ] Automated scheduled job discovery.
- [ ] Application preparation and approval workflow.
- [ ] Production deployment.

---

## Future Vision

The long-term goal of CareerPilot is to build a personal AI job-search assistant that can:

- Continuously discover relevant opportunities.
- Understand candidate skills and career preferences.
- Rank jobs intelligently.
- Explain why a job is suitable or unsuitable.
- Identify skill gaps and recommend learning paths.
- Prepare tailored resumes and application messages.
- Track application progress.
- Notify candidates about relevant opportunities.

The candidate remains in control of final application decisions and submissions.

---

## Author

**Hari Krishna**

Software Developer | Python | React | FastAPI | TypeScript

GitHub: https://github.com/khari759

---

## License

This project is currently under active development. Licensing terms will be added separately.
