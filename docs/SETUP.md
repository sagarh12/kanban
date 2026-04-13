# Local Development Setup

## Prerequisites

- Docker & Docker Compose
  - [macOS/Windows: Docker Desktop](https://www.docker.com/products/docker-desktop)
  - Linux: `sudo apt install docker.io docker-compose`
- macOS/Linux: Bash shell
- Windows: PowerShell or Git Bash (if using .bat scripts)

## Quick Start

### 1. Clone or navigate to project

```bash
cd /path/to/pm
```

### 2. Set up environment variables

Copy the example .env file and configure:

```bash
cp .env.example .env
```

Edit `.env` and set `OPENROUTER_API_KEY`:

```
OPENROUTER_API_KEY=sk_your_actual_key_here
```

Get your OpenRouter API key from https://openrouter.ai

### 3. Start the application

**macOS/Linux:**

```bash
chmod +x scripts/start.sh scripts/stop.sh
./scripts/start.sh
```

**Windows:**

```cmd
.\scripts\start.bat
```

### 4. Access the application

Open your browser and go to:

```
http://localhost:3000
```

You should see a "Hello World" HTML page from the backend confirming the setup works.

### 5. Check API health

```bash
curl http://localhost:3000/api/health
```

Expected response:

```json
{"status": "ok", "message": "Kanban API is running"}
```

## Stopping the Application

**macOS/Linux:**

```bash
./scripts/stop.sh
```

**Windows:**

```cmd
.\scripts\stop.bat
```

## Troubleshooting

### Docker not found

Ensure Docker is installed and running:

```bash
docker --version
docker compose version
```

### Port 3000 already in use

Either:
1. Stop the service using port 3000
2. Edit `docker-compose.yml` and change the port mapping

### Database not initializing

The database is automatically initialized on first run. If it fails:

```bash
# Access the container
docker compose exec app bash

# Initialize manually
python -c "from db.database import init_db; init_db()"
```

### View application logs

```bash
docker compose logs -f app
```

To follow logs for a specific service:

```bash
docker compose logs -f app --tail=100
```

### Clear everything and start fresh

```bash
docker compose down -v
rm -f kanban.db
./scripts/start.sh
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENROUTER_API_KEY` | OpenRouter API key | Yes (for AI features) |
| `DATABASE_URL` | SQLite database path | No (defaults to `./kanban.db`) |
| `JWT_SECRET` | Secret for JWT tokens | No (dev default used) |
| `AI_MODEL` | AI model to use | No (defaults to `openai/gpt-oss-120b`) |
| `DEBUG` | Debug mode | No (defaults to False) |

## File Structure During Run

After starting, the Docker container structure looks like:

```
/app
├── main.py                   # FastAPI app
├── models.py                 # Pydantic models
├── requirements.txt
├── db/
│   └── database.py          # Database utilities
├── static/                   # Built frontend (mounted)
│   ├── .next/
│   └── public/
└── kanban.db               # SQLite database (persisted in volume)
```

## Development Workflow

### Making changes to backend

Edit files in `backend/` - the container is running with `--reload`, so changes take effect immediately:

```bash
# Edit a file
vim backend/main.py

# Changes are live - refresh browser
```

### Making changes to frontend

Edit files in `frontend/` and rebuild:

```bash
# Stop the app
./scripts/stop.sh

# Make changes in frontend/

# Start again (rebuilds frontend)
./scripts/start.sh
```

### Database Changes

The SQLite database file (`kanban.db`) is persisted in a Docker volume and survives restarts.

To reset the database:

```bash
docker compose down -v
./scripts/start.sh
```

## Testing

### Backend Tests

```bash
docker compose exec app pytest tests/ -v --cov=.
```

### Frontend Tests

```bash
cd frontend
npm run test:unit
npm run test:e2e
```

## Performance

- Container startup: ~10-15 seconds
- API response time: <100ms (health check)
- Hot-reload: ~1-2 seconds

## Next Steps

1. Verify the hello world endpoint works at http://localhost:3000/api/hello
2. Check the frontend is being served at http://localhost:3000
3. Move on to Part 3: Add authentication and Kanban board integration
