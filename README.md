<div align="center">

# 🎯 EchoBrief

### AI Meeting Intelligence Platform

**Transform meetings into structured, searchable organizational intelligence.**

[![CI](https://github.com/yourusername/echobrief/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/echobrief/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![React 18](https://img.shields.io/badge/react-18-61dafb.svg)](https://reactjs.org)

</div>

---

## 📋 Overview

EchoBrief is a full-stack SaaS platform that converts meeting audio into structured knowledge — summaries, action items, decisions, topics, risks, and searchable organizational memory. Built with production-grade architecture to demonstrate real-world software engineering.

### Key Features

- 🎙️ **Meeting Processing Pipeline** — Upload or simulate recordings with full transcription
- 🧠 **AI-Powered Analysis** — Extract summaries, action items, decisions, topics, and risks
- 🔍 **Semantic Search** — FAISS-based vector search across all meeting transcripts (< 300ms)
- 👥 **Speaker Diarization** — Multi-speaker separation with color-coded transcript view
- 🎭 **Sentiment Analysis** — Per-segment sentiment scoring with visual indicators
- 📊 **Productivity Scoring** — AI-calculated meeting effectiveness scores (0-100)
- 💬 **Slack Integration** — Post meeting summaries to Slack channels
- 📅 **Google Calendar** — Create follow-up events from action items
- 🔐 **JWT Authentication** — Secure user authentication and authorization
- 📈 **Analytics Dashboard** — Metrics, trends, and system health monitoring

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React + Vite)                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐          │
│  │Dashboard │ │Meeting   │ │Search    │ │Analytics │          │
│  │  Page    │ │Detail    │ │  Page    │ │  Page    │          │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘          │
│                    ↕ REST API (JSON)                            │
├─────────────────────────────────────────────────────────────────┤
│                     Backend (FastAPI)                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API Routes Layer                       │  │
│  │  auth │ meetings │ search │ analytics │ integrations     │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   Services Layer                          │  │
│  │  AI Analysis │ Search │ Transcription │ Integrations     │  │
│  │  (Prompts + Retry + Structured JSON)                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    Data Layer                             │  │
│  │  SQLAlchemy ORM │ Pydantic Schemas │ FAISS Index         │  │
│  └──────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  SQLite/PostgreSQL │ FAISS Vector DB │ Redis Cache (optional)  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+** — Backend runtime
- **Node.js 20+** — Frontend build
- **pip** — Python package manager

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/echobrief.git
cd echobrief
cp .env.example .env
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Start Backend

```bash
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Create the SQLite database automatically
- Seed 16 realistic meetings with full transcripts
- Initialize the FAISS search index
- Start the API server at `http://localhost:8000`

### 4. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`

### 5. Login

Use the demo credentials:
- **Email:** `demo@echobrief.ai`
- **Password:** `demo123`

---

## 🐳 Docker Setup

```bash
docker-compose up --build
```

This starts:
- **PostgreSQL** on port 5432
- **Redis** on port 6379
- **Backend** on port 8000
- **Frontend** on port 3000

---

## 📚 API Documentation

With the backend running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/auth/register` | Register new user |
| `POST` | `/api/v1/auth/login` | Authenticate user |
| `GET` | `/api/v1/auth/me` | Get current user profile |
| `GET` | `/api/v1/meetings` | List all meetings |
| `GET` | `/api/v1/meetings/{id}` | Get meeting details |
| `POST` | `/api/v1/meetings` | Create new meeting |
| `PATCH` | `/api/v1/meetings/{id}/action-items/{item_id}` | Update action item |
| `POST` | `/api/v1/search` | Semantic search |
| `GET` | `/api/v1/analytics` | Dashboard metrics |
| `POST` | `/api/v1/integrations/slack/post-summary` | Post to Slack |
| `POST` | `/api/v1/integrations/calendar/create-event` | Create calendar event |

### AI Analysis Output Format

```json
{
  "summary_short": "Concise 2-3 sentence summary",
  "summary_detailed": "Detailed multi-paragraph summary",
  "action_items": [
    {
      "task": "Update API documentation",
      "owner": "Sarah Chen",
      "deadline": "End of week",
      "priority": "high"
    }
  ],
  "decisions": [
    {
      "content": "Adopt TypeScript for all new components",
      "made_by": "Marcus Johnson",
      "context": "Improves type safety",
      "category": "technical"
    }
  ],
  "topics": [
    {
      "name": "Sprint Progress Review",
      "duration_percentage": 35.2,
      "summary": "Team reviewed progress against sprint goals"
    }
  ],
  "risks": [
    {
      "content": "API rate limits may impact performance",
      "severity": "high",
      "mitigation": "Implement caching layer"
    }
  ],
  "productivity_score": 78.5,
  "sentiment_overall": "positive"
}
```

---

## 📁 Project Structure

```
EchoBrief/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py                 # Auth + DB dependencies
│   │   │   └── routes/
│   │   │       ├── auth.py             # Login / Register
│   │   │       ├── meetings.py         # Meeting CRUD
│   │   │       ├── search.py           # Semantic search
│   │   │       ├── analytics.py        # Dashboard metrics
│   │   │       └── integrations.py     # Slack + Calendar
│   │   ├── core/
│   │   │   ├── config.py              # Pydantic settings
│   │   │   ├── database.py            # SQLAlchemy async engine
│   │   │   └── security.py            # JWT + password hashing
│   │   ├── models/                    # SQLAlchemy ORM models
│   │   │   ├── user.py
│   │   │   ├── meeting.py
│   │   │   ├── transcript.py
│   │   │   ├── action_item.py
│   │   │   ├── decision.py
│   │   │   ├── topic.py
│   │   │   ├── risk.py
│   │   │   └── embedding.py
│   │   ├── schemas/
│   │   │   └── schemas.py             # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── ai_analysis_service.py # Core AI engine
│   │   │   ├── search_service.py      # FAISS vector search
│   │   │   ├── integration_service.py # Slack + Calendar
│   │   │   └── prompts.py            # LLM prompt templates
│   │   ├── seed_data.py              # Mock dataset generator
│   │   └── main.py                   # FastAPI app entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Sidebar.jsx
│   │   │   └── Header.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── MeetingDetailPage.jsx
│   │   │   ├── SearchPage.jsx
│   │   │   └── AnalyticsPage.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css                 # Complete design system
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docker/
│   ├── backend.Dockerfile
│   └── frontend.Dockerfile
├── .github/workflows/ci.yml
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧠 AI/LLM Architecture

### Prompt Engineering System

EchoBrief uses a modular prompt template system (`services/prompts.py`) with:

- **Template validation** — Required variables checked before rendering
- **Structured JSON enforcement** — Prompts explicitly request JSON output
- **Retry logic** — 3 attempts with fallback on malformed responses
- **Deterministic output** — Low temperature (0.2-0.3) for consistent extraction

### Mock vs. Real AI

The system operates in two modes controlled by environment variables:

| Mode | Config | Behavior |
|------|--------|----------|
| **Mock** (default) | `USE_MOCK_AI=true` | Realistic simulated responses, no API key needed |
| **Real** | `USE_MOCK_AI=false` | OpenAI API calls with structured extraction |

Swapping modes requires **zero code changes** — only environment variable updates.

---

## 🔍 Semantic Search

### How It Works

1. **Indexing**: Meeting transcripts are split into chunks, each embedded using `sentence-transformers` (`all-MiniLM-L6-v2`, 384 dimensions)
2. **Storage**: Vectors stored in FAISS `IndexFlatIP` (inner product, equivalent to cosine similarity after normalization)
3. **Query**: User queries are embedded and searched against the index
4. **Ranking**: Results ranked by cosine similarity with meeting metadata

### Performance

- **Index type**: `IndexFlatIP` (exact search, suitable for < 100K vectors)
- **Target latency**: < 300ms
- **Fallback**: Keyword-based search when FAISS is unavailable

---

## 📊 Advanced Features

### 1. Speaker Diarization
- Color-coded speakers in transcript view
- Speaker legend with unique colors per participant
- Distinct speaker labels per segment

### 2. Sentiment Analysis
- Per-segment sentiment scoring (positive/neutral/negative)
- Visual sentiment dots in transcript view
- Overall meeting sentiment aggregation
- Sentiment distribution in analytics

### 3. AI Productivity Score
Composite score (0-100) based on:
- **Decision density** — More decisions = higher score
- **Action item clarity** — Items with owners + deadlines score higher
- **Speaker balance** — Multiple speakers indicates collaboration
- **Meeting focus** — Optimal transcript length indicates focus

Displayed as an animated radial gauge on meeting detail pages.

---

## 🔧 Scalability Notes

### Current Architecture Supports:

| Metric | Target | Approach |
|--------|--------|----------|
| Meetings | 1,000+ | SQL with proper indexing |
| Search latency | < 300ms | FAISS in-memory with `IndexFlatIP` |
| AI processing | < 3s/batch | Async pipeline, mock responses |
| Concurrent users | 100+ | FastAPI async + connection pooling |

### Production Scaling Path:

1. **Database**: Switch `DATABASE_URL` to PostgreSQL (already supported via SQLAlchemy)
2. **Search**: Upgrade to `IndexIVFFlat` or `HNSW` for 1M+ vectors
3. **Caching**: Enable Redis for frequently accessed meetings
4. **AI**: Add worker queue (Celery/RQ) for async processing
5. **Storage**: Move to S3/GCS for audio file storage
6. **Deploy**: Kubernetes with horizontal pod autoscaling

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 + Vite | Modern SPA with fast HMR |
| Styling | Vanilla CSS | Custom design system, no framework lock-in |
| Backend | FastAPI | High-performance async Python API |
| ORM | SQLAlchemy 2.0 | Async database operations |
| Validation | Pydantic v2 | Request/response schemas |
| Auth | python-jose + passlib | JWT tokens + bcrypt hashing |
| Search | FAISS + sentence-transformers | Sub-300ms vector search |
| Database | SQLite / PostgreSQL | Development / Production |
| Containers | Docker + docker-compose | Reproducible deployments |
| CI/CD | GitHub Actions | Automated build + test |

---

## 📄 License

MIT License — feel free to use this project for learning, portfolios, and interviews.

---

<div align="center">

**Built with ❤️ as a portfolio project demonstrating production-grade full-stack engineering.**

</div>
