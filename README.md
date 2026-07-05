# Distributed Job Scheduler Platform

A production-inspired, full-stack Distributed Job Scheduler monorepo built from scratch. It uses a high-performance database-backed queue scheduler to coordinate and claim workloads across clustered node instances without duplicate execution.

---

## 🚀 Tech Stack

- **Backend API:** Python 3.11+, FastAPI, SQLAlchemy (async pg engine), Pydantic v2, PyJWT, Passlib (bcrypt)
- **Scheduler Engine:** Standalone asyncio worker daemon, cron schedule compiler (`croniter`), PostgreSQL atomic claiming (`SELECT ... FOR UPDATE SKIP LOCKED`), Redis distributed synchronization lock manager
- **Database:** PostgreSQL (with Alembic for automated migrations)
- **Frontend Dashboard:** React 18, TypeScript, Vite, TanStack Query, Recharts, Tailwind CSS v3, Native WebSockets
- **AI Triage:** Anthropic Claude API for failure analysis (with contextual sqlite simulation stubs for offline tests)
- **Infrastructure:** Docker Compose orchestration

---

## 📁 Project Structure

```
distributed-job-scheduler/
├── backend/
│   ├── common/              # Shared package: models, database config, Pydantic schemas, LLM service
│   ├── api_service/         # REST API endpoints, JWT auth, WebSockets publisher
│   ├── worker_service/      # Queue poller daemon, cron scheduler loop
│   ├── migrations/          # Alembic database migrations scripts
│   ├── tests/               # Pytest suite (concurrency tests, backoff validations)
│   ├── requirements.txt     # Python requirements manifest
│   └── Dockerfile           # Unified backend container packaging
├── frontend/                # React Vite dashboard SPA
│   ├── src/                 # App interface views & API fetch mappings
│   └── Dockerfile           # Frontend web server packaging
├── docs/                    # Documentation
│   ├── architecture-diagram.md
│   ├── er-diagram.md
│   ├── api-documentation.md
│   └── design-decisions.md
├── docker-compose.yml       # Full stack deployment file
└── README.md
```

---

## ⚡ Quick Start

### 1. Build and Run the Complete Stack
You can start the PostgreSQL database, Redis instance, API Service, Worker Daemon, and React Frontend Dashboard with one command:

```bash
docker compose up --build
```

Access the components:
- **React Dashboard:** `http://localhost:5173/`
- **FastAPI REST API Docs (Swagger UI):** `http://localhost:8000/docs`
- **PostgreSQL Database:** `localhost:5432` (user/password: `postgres`/`postgres`)
- **Redis Cache:** `localhost:6379`

*To enable live Claude AI summaries on Dead Letter jobs, make sure to export your API key before launching:*
```bash
$env:ANTHROPIC_API_KEY="your-api-key"   # PowerShell
export ANTHROPIC_API_KEY="your-api-key" # Bash
```

---

## 🧪 Running Automated Tests

We have written a comprehensive suite of unit and integration tests inside `backend/tests/` to guarantee execution correctness under concurrency:
- **Atomic Claiming Integration Test:** Validates that multiple worker instances running concurrently against the same queue database session never claim or execute the same job twice (using SQLite in-memory locks for tests, and SQL native `SKIP LOCKED` in PostgreSQL).
- **Retry Backoff Test:** Checks delay calculations for `FIXED`, `LINEAR`, and `EXPONENTIAL` retry strategies.
- **Cron Scheduler Test:** Confirms correct next execution calculations.
- **AI Summary Service Test:** Validates contextual error parsing.
- **Token Bucket Rate Limiting Test:** Validates that the worker correctly consumes rate limit tokens and handles Redis connections.

### How to Run Tests Locally:

1. **Activate Virtual Environment:**
   ```bash
   # Windows PowerShell
   .\venv\Scripts\activate
   ```
2. **Execute Pytest:**
   ```bash
   # Run tests with PYTHONPATH set to backend
   $env:PYTHONPATH="backend"
   .\venv\Scripts\pytest backend/tests/
   ```

---

## 🎯 What's Implemented vs Out of Scope

- [x] **Relational Schema:** Multi-table schema covering organizations, projects, queues, jobs, executions, scheduled cron definitions, workers, heartbeats, logs, and DLQ entries.
- [x] **Concurrency & Locking:** Real-time database `SKIP LOCKED` updates for concurrent claims. Redis-backed `Idempotency-Key` tracking and distributed configuration locks.
- [x] **Standalone Worker Daemon:** Asyncio queue poller supporting priority rank, worker check-ins, heartbeats, and graceful SIGTERM/SIGINT teardowns.
- [x] **Cron Scheduling Engine:** Autonomous scheduler checking due templates, parsing cron syntax, and calculating next iterations.
- [x] **Full-Featured Dashboard UI:** Live updates via native WebSockets, throughput graphs, status overview cards (pause/resume controls), job ledger logs, and worker load statistics.
- [x] **AI Failure summaries (Bonus):** Integrates Claude API to analyze execution logs, generate plain-English diagnoses, and save triages on the DLQ job cards.
- [x] **Distributed Rate Limiting (Bonus):** Redis-based Lua token bucket script to throttle job claiming per queue.
- [x] **Telemetry & Metrics:** Aggregate REST queries for throughput rates and queue backlog loads.
