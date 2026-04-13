"""
Kanban Project Management Backend
FastAPI application entry point
"""

import mimetypes
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse

load_dotenv()

from api.auth import router as auth_router
from api.chat import router as chat_router
from api.kanban import router as kanban_router
from db.database import init_db, seed_test_data

static_path = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing database...")
    init_db()
    seed_test_data()
    print("Database ready!")
    yield
    print("Shutting down...")


app = FastAPI(title="Kanban API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(auth_router)
app.include_router(kanban_router)
app.include_router(chat_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "Kanban API is running"}


# Serve Next.js static assets (/_next/...) explicitly before the catch-all
@app.get("/_next/{path:path}")
async def serve_next_static(path: str):
    file_path = static_path / "_next" / path
    if file_path.exists() and file_path.is_file():
        media_type, _ = mimetypes.guess_type(str(file_path))
        return FileResponse(str(file_path), media_type=media_type or "application/octet-stream")
    raise HTTPException(status_code=404, detail="Not found")


# Serve root-level static assets (favicon, svg, etc.)
@app.get("/favicon.ico")
async def favicon():
    f = static_path / "favicon.ico"
    if f.exists():
        return FileResponse(str(f))
    raise HTTPException(status_code=404)


# SPA catch-all: serve index.html for all other routes
@app.get("/", response_class=HTMLResponse)
@app.get("/{path:path}", response_class=HTMLResponse)
async def serve_spa(path: str = ""):
    index_path = static_path / "index.html"
    if index_path.exists():
        with open(index_path) as f:
            return f.read()

    return """<!DOCTYPE html>
<html>
<head><title>Kanban Studio</title>
<style>body{font-family:Arial,sans-serif;margin:40px;color:#032147;background:#f7f8fb}
.card{padding:24px;border:1px solid rgba(3,33,71,.08);border-radius:16px;background:#fff;max-width:480px}
code{background:#eee;padding:2px 6px;border-radius:4px;font-size:13px}</style>
</head>
<body><div class="card">
<h1>Kanban Studio</h1>
<p style="color:#888">Frontend not built yet. Run <code>npm run build</code> in the frontend directory.</p>
<p>API: <a href="/api/health">/api/health</a></p>
</div></body></html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
