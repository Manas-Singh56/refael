# Refael — Pharmacogenomics Clinical Decision Support Platform

A full-stack web application that helps clinicians assess **drug-gene interactions** for patients. Select a patient and a drug, and Refael analyzes the patient's genetic profile to produce risk assessments, dosing recommendations, and safer alternatives.

## Features

- **Patient Management** — Create, search, and view patients with detailed genetic profiles
- **Drug Catalog** — Browse 10+ drugs with full pharmacogenomic interaction data
- **Single-Drug Analysis** — Assess drug safety against a patient's CYP450/DPYD genotype
- **Multi-Drug Analysis** — Detect enzyme competition when multiple drugs share metabolic pathways
- **Quick Check** — Stateless drug check using raw genetic profile JSON (no patient record required)
- **Risk Classification** — Four-tier risk system: LOW → MODERATE → HIGH → CONTRAINDICATED
- **Alternative Suggestions** — Automatically finds safer same-class alternatives for high-risk drugs
- **Clinical Summaries** — Generated markdown reports with phenotype-specific recommendations
- **JWT Authentication** — Secure session-based access control

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Zustand, Axios, React Router v6 |
| Backend | FastAPI, SQLAlchemy 2.0 (async), Pydantic v2 |
| Database | PostgreSQL (asyncpg) |
| Auth | JWT (python-jose), bcrypt |
| Infra | Docker, Docker Compose, Kubernetes |
| Design | Vanilla CSS — dark glassmorphism theme |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local frontend dev)
- Python 3.11+ (for local backend dev)
- PostgreSQL 16 (or use Docker)

### Run with Docker Compose

```bash
cd infra/docker
docker-compose up --build
```

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Local Development

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Set env vars (or use .env file)
export DATABASE_URL=postgresql+asyncpg://refael:refael@localhost:5432/refael
export SECRET_KEY=your-dev-secret-key

uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend
npm install
echo "VITE_API_URL=http://localhost:8000" > .env
npm run dev
```

### Demo Credentials

```
Email:    admin@refael.health
Password: refael2026
```

## Project Structure

```
refael/
├── backend/
│   └── app/
│       ├── api/v1/endpoints/   # REST endpoints (auth, patients, drugs, analysis)
│       ├── core/               # Config, security, dependencies
│       ├── crud/               # Database CRUD operations
│       ├── db/                 # Session, base model, seed data
│       ├── models/             # SQLAlchemy ORM models
│       ├── schemas/            # Pydantic request/response schemas
│       ├── services/           # PGx analyzer, diagnostic engine, LLM service
│       └── main.py             # FastAPI application entry point
├── frontend/
│   └── src/
│       ├── api/                # Axios API service layer
│       ├── components/         # Reusable UI components
│       ├── hooks/              # Custom React hooks
│       ├── pages/              # Page components (Dashboard, Drugs, Analysis, etc.)
│       ├── state/              # Zustand stores
│       ├── types/              # TypeScript type definitions
│       ├── App.tsx             # Router configuration
│       └── index.css           # Design system
├── infra/
│   ├── docker/                 # Docker Compose configuration
│   └── kubernetes/             # K8s deployment manifests
└── docs/                       # Architecture, API, and setup documentation
```

## Seed Data

The database is automatically seeded on first startup with:

- **1 admin user** (admin@refael.health)
- **5 genes** (CYP2D6, CYP2C19, CYP2C9, CYP3A4, DPYD)
- **10 drugs** across 7 classes (opioids, antiplatelets, PPIs, SSRIs, anticoagulants, statins, chemo)
- **3 patients** with distinct high-risk genetic profiles

## License

MIT
