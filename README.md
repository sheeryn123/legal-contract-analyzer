# Legal Contract Analyzer

An AI-powered contract review platform that enables legal teams to upload contracts, automatically extract clauses and entities, receive risk scoring, compare document versions, and check compliance against configurable rules.

## Features

- **Contract Upload & Processing**: Upload PDF, DOCX, or TXT contracts with automatic text extraction
- **NLP-Powered Analysis**: SpaCy NER for legal entities (parties, dates, monetary amounts, obligations), clause classification, and semantic analysis
- **Risk Scoring Engine**: Configurable risk rules that detect liability exposure, unfavorable terms, and compliance gaps across 12+ clause types
- **Version Comparison**: Word-level and clause-level diff with semantic similarity matching, change impact scoring, and risk delta tracking
- **Team Workspaces**: Multi-tenant JWT authentication with role-based access control (owner, admin, member, viewer)
- **PDF Report Generation**: Export comprehensive analysis reports with executive summary, risk breakdown, and recommendations
- **Audit Logging**: Full audit trail for all contract actions

## Architecture

```
Frontend (React + TailwindCSS)
    |
    v
FastAPI Backend (REST API)
    |
    +-- SQLAlchemy ORM --> PostgreSQL
    +-- Celery Workers --> Redis (broker)
    +-- NLP Pipeline (SpaCy, Sentence-Transformers, LangChain)
```

## Tech Stack

### Backend
- **FastAPI** - Async Python web framework
- **SQLAlchemy 2.0** - Async ORM with PostgreSQL
- **Alembic** - Database migrations
- **Celery** - Distributed task queue for async analysis
- **Redis** - Caching and message broker
- **SpaCy** - NLP entity extraction
- **Sentence-Transformers** - Semantic clause similarity
- **LangChain** - LLM-powered analysis (optional)
- **ReportLab** - PDF report generation
- **pytest** - 60+ tests

### Frontend
- **React 18** - UI framework
- **React Router v6** - Client-side routing
- **Zustand** - State management
- **TailwindCSS** - Utility-first styling
- **Axios** - HTTP client
- **Lucide React** - Icons
- **React Dropzone** - File upload

### Infrastructure
- **Docker Compose** - Multi-service orchestration
- **GitHub Actions** - CI/CD pipeline
- **PostgreSQL 15** - Primary database
- **Redis 7** - Cache and message broker

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/your-org/legal-contract-analyzer.git
cd legal-contract-analyzer

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# API: http://localhost:8000
# API docs: http://localhost:8000/docs
```

### Local Development

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Start PostgreSQL and Redis (via Docker or locally)
# Update .env with local database URLs

# Run migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

#### Running Tests

```bash
cd backend
pytest tests/ -v --tb=short --cov=app
```

## Project Structure

```
legal-contract-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route handlers
│   │   ├── core/         # Security, audit, exceptions
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   ├── services/     # Business logic layer
│   │   ├── nlp/          # NLP pipeline (extraction, classification, risk scoring)
│   │   └── tasks/        # Celery async tasks
│   ├── tests/            # pytest test suite (60+ tests)
│   └── alembic/          # Database migrations
├── frontend/
│   └── src/
│       ├── api/          # Axios API client modules
│       ├── stores/       # Zustand state management
│       ├── components/   # React components (Layout, Auth, Contract, Analysis, etc.)
│       └── pages/        # Route-level page components
├── docker-compose.yml
└── .github/workflows/    # CI/CD pipeline
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Get current user |
| POST | `/api/contracts/` | Upload contract |
| GET | `/api/contracts/` | List contracts |
| GET | `/api/contracts/{id}` | Get contract details |
| GET | `/api/contracts/dashboard` | Dashboard stats |
| POST | `/api/analysis/{id}` | Trigger analysis |
| GET | `/api/clauses/contract/{id}` | Get contract clauses |
| POST | `/api/comparison/` | Compare two contracts |
| POST | `/api/reports/generate` | Generate PDF report |
| GET | `/api/risk-rules/` | List risk rules |
| POST | `/api/risk-rules/` | Create custom rule |
| GET | `/api/teams/current` | Get team details |

## Risk Scoring

The risk scoring engine evaluates contracts across 12 clause categories:

- **Termination** - Unilateral termination, short notice periods, no cure periods
- **Liability** - Unlimited liability, consequential damages exposure
- **Indemnification** - Broad/one-sided indemnification obligations
- **Confidentiality** - Perpetual obligations, overly broad definitions
- **Intellectual Property** - Full IP assignment, work-for-hire concerns
- **Payment** - Late penalties, immediate payment terms
- **Warranty** - AS-IS disclaimers, warranty exclusions
- **Non-Compete** - Geographic scope, duration concerns
- **Force Majeure** - Scope and applicability
- **Dispute Resolution** - Jurisdiction and arbitration terms
- **Assignment** - Restrictions and change of control
- **Insurance** - Coverage requirements

Risk levels: **Low** (0-3) | **Medium** (3-5.5) | **High** (5.5-8) | **Critical** (8-10)

## License

MIT
