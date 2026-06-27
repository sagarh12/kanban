# kanban

> A full-stack Kanban board with drag-and-drop, JWT authentication, and an AI assistant — Next.js frontend, FastAPI backend.

A task-management board where you organize work into columns and drag cards between them, with secure user accounts and an AI chat assistant to help plan and break down tasks.

## Features

- **Drag-and-drop board** — reorder cards and move them across columns with `@dnd-kit`
- **Secure auth** — JWT-based authentication (`python-jose`) with protected API routes
- **AI assistant** — OpenAI-powered chat (`/api/chat`) to help plan, summarize, and break down tasks
- **Persistent storage** — board state and users stored via the backend `db` layer
- **Tested on both ends** — frontend unit + end-to-end tests, backend `pytest` with coverage

## Tech stack

| Layer | Tools |
|-------|-------|
| Frontend | Next.js, React, `@dnd-kit` (core/sortable), clsx |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Auth | JWT via `python-jose` |
| AI | OpenAI API |
| Testing | Pytest (+coverage, asyncio), unit & e2e (frontend) |

## Project structure

```
frontend/   Next.js app — UI, board, tests
backend/    FastAPI app
  ├─ api/        auth.py · chat.py · kanban.py   (route handlers)
  ├─ ai/         OpenAI client
  ├─ db/         persistence
  ├─ middleware/ auth & request middleware
  └─ models.py   Pydantic models
docs/       PLAN.md · SETUP.md
```

## Getting started

**Backend**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # add OPENAI_API_KEY + JWT secret
uvicorn main:app --reload   # http://localhost:8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev                 # http://localhost:3000
```

## Testing

```bash
# backend
cd backend && pytest --cov

# frontend
cd frontend
npm run test:unit
npm run test:e2e
npm run test:all
```

See [`docs/SETUP.md`](docs/SETUP.md) for full setup details and [`docs/PLAN.md`](docs/PLAN.md) for the design.
