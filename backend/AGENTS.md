# Backend Architecture & Planning

## Technology Stack

- **Framework**: FastAPI (latest)
- **Language**: Python 3.11+
- **Package Manager**: uv
- **Database**: SQLite (local file-based)
- **AI Integration**: OpenRouter API (OpenAI SDK compatible)
- **Authentication**: JWT tokens stored in localStorage (MVP)
- **Deployment**: Docker container (local development focus)

## Project Structure (To Be Created)

```
backend/
├── main.py                # FastAPI application entry point
├── requirements.txt       # Python dependencies (or pyproject.toml with uv)
├── .env.example          # Environment variables template
├── schema.sql            # SQLite schema creation script
├── api/
│   ├── __init__.py
│   ├── auth.py          # Authentication routes
│   ├── kanban.py        # Kanban CRUD routes
│   └── chat.py          # AI chat routes
├── models/
│   ├── __init__.py
│   ├── user.py          # User Pydantic models
│   ├── kanban.py        # Board, Column, Card models
│   └── chat.py          # Chat message models
├── db/
│   ├── __init__.py
│   └── database.py      # SQLite connection, initialization, queries
├── ai/
│   ├── __init__.py
│   └── client.py        # OpenRouter/AI integration
├── middleware/
│   ├── __init__.py
│   └── auth.py          # JWT token validation middleware
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_kanban.py
│   ├── test_chat.py
│   └── conftest.py      # Pytest fixtures
└── docker/
    ├── Dockerfile       # Multi-stage build
    └── docker-compose.yml
```

## Environment Variables

```
# .env (in project root)
OPENROUTER_API_KEY=sk_...
DATABASE_URL=sqlite:///./kanban.db
JWT_SECRET=your-secret-key-here
AI_MODEL=openai/gpt-oss-120b
```

## Database Design (SQLite)

### Tables

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,  -- For future; MVP uses hardcoded
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Boards table
CREATE TABLE boards (
    id TEXT PRIMARY KEY,  -- e.g., board-user-1
    user_id INTEGER NOT NULL REFERENCES users(id),
    title TEXT DEFAULT 'My Board',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Columns table
CREATE TABLE columns (
    id TEXT PRIMARY KEY,  -- e.g., col-backlog
    board_id TEXT NOT NULL REFERENCES boards(id),
    title TEXT NOT NULL,
    position INTEGER NOT NULL,  -- For ordering
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Cards table
CREATE TABLE cards (
    id TEXT PRIMARY KEY,  -- e.g., card-1
    column_id TEXT NOT NULL REFERENCES columns(id),
    title TEXT NOT NULL,
    details TEXT,
    position INTEGER NOT NULL,  -- For ordering within column
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chat messages table
CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    board_id TEXT NOT NULL REFERENCES boards(id),
    role TEXT NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    metadata JSON,  -- For storing mutations applied, etc.
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Relationships
- users → boards (1 to many)
- boards → columns (1 to many)
- columns → cards (1 to many)
- boards → chat_messages (1 to many)

### Design Rationale
- Text IDs (e.g., "card-1") to match frontend usage
- Timestamps for audit trail
- Position fields for ordering (cheaper than relying on row order)
- Metadata JSON for extensibility (chat mutations, etc.)
- SQLite chosen for simplicity and local development

## API Endpoints (Overview)

### Authentication
- `POST /api/auth/login` - Login with credentials
- `GET /api/auth/me` - Get current user
- `POST /api/auth/logout` - Logout (optional)

### Kanban
- `GET /api/board` - Get full board state
- `POST /api/board/columns/{id}/rename` - Rename column
- `POST /api/cards` - Create card
- `PUT /api/cards/{id}` - Update card
- `DELETE /api/cards/{id}` - Delete card
- `PUT /api/cards/{id}/move` - Move card to column/position

### Chat
- `POST /api/chat` - Send message, AI responds with mutations
- `GET /api/chat/history` - Get conversation history

### Health
- `GET /api/health` - Health check

## Authentication Flow (MVP)

1. User submits login form (hardcoded: "user" / "password")
2. Backend validates & returns JWT token
3. Frontend stores token in localStorage
4. Frontend includes `Authorization: Bearer <token>` in all requests
5. Backend middleware validates token on protected routes
6. JWT includes user_id claim for database queries

## Pydantic Models

### Core Models
```python
# User-related
class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user_id: int

# Kanban models
class CardData(BaseModel):
    id: str
    title: str
    details: str

class ColumnData(BaseModel):
    id: str
    title: str
    card_ids: List[str]

class BoardState(BaseModel):
    columns: List[ColumnData]
    cards: Dict[str, CardData]

# Chat models
class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str

class AIResponse(BaseModel):
    response: str
    actions: List[Dict[str, Any]] = []  # Kanban mutations
```

## AI Integration (OpenRouter)

### Setup
- Use OpenAI SDK pointing to OpenRouter endpoint: `https://openrouter.ai/api/v1`
- Model: `openai/gpt-oss-120b` (as specified in AGENTS.md)
- Structured outputs for enforcing response format

### Request Format
```json
{
  "prompt": "...",
  "board_state": { /* full board JSON */ },
  "conversation_history": [ /* last 5-10 messages */ ]
}
```

### Response Format
```json
{
  "response": "Text answer to user",
  "actions": [
    {
      "type": "createCard",
      "columnId": "col-backlog",
      "title": "Card title",
      "details": "Card details"
    },
    {
      "type": "moveCard",
      "cardId": "card-1",
      "targetColumnId": "col-done"
    }
  ]
}
```

## Error Handling

- **401 Unauthorized**: Missing or invalid token
- **400 Bad Request**: Invalid input
- **404 Not Found**: Resource doesn't exist
- **500 Internal Server Error**: Database/AI errors
- All errors include JSON response with message

## Middleware

### Auth Middleware
- Intercepts all `/api/*` routes (except login)
- Validates JWT token from `Authorization` header
- Attaches user info to request context
- Returns 401 if invalid

## Testing Strategy

### Unit Tests (pytest)
- Test each route with valid/invalid input
- Mock database and AI calls
- Test auth middleware
- Test database operations in isolation
- Coverage target: 80%

### Integration Tests
- Test full flow: login → create board → add card → query → verify
- Use temporary SQLite database for tests
- Test AI response parsing

### Fixtures (conftest.py)
- Test user creation
- Test board initialization
- Test database cleanup

## Running Locally

```bash
# Install dependencies
uv install

# Set up database
python -c "from db.database import init_db; init_db()"

# Run dev server (FastAPI auto-reloads)
uvicorn main:app --reload --port 8000

# Run tests
pytest tests/ -v --cov=. --cov-report=html

# Run with Docker
docker-compose up
```

## CI/CD Considerations

- GitHub Actions to run tests on PR
- Docker image built and pushed on merge to main
- Run linting: `ruff check .`
- Run type checking: `mypy`

## Security Notes (for MVP)

- **Hardcoded credentials**: Only for MVP (user/password)
- **JWT secret**: Should be in .env, not committed
- **Database**: SQLite fine for local dev; migrate to PostgreSQL for production
- **CORS**: Configured to allow frontend at localhost:3000
- **Logging**: Include request IDs for tracing

## Scaling Notes for Future

- Replace SQLite with PostgreSQL
- Add connection pooling with asyncpg
- Implement proper user authentication (password hashing with bcrypt)
- Add rate limiting
- Add WebSocket support for real-time board updates
- Cache frequently accessed data (Redis)

## Development Workflow

1. Write tests first (TDD)
2. Implement endpoint
3. Test with curl/Postman
4. Update API documentation
5. Run full test suite
6. Commit with descriptive message

## Documentation Files to Generate

- `docs/SETUP.md` - Local development setup
- `docs/API.md` - API endpoint documentation
- `docs/DATABASE.md` - Database schema & design
- `docs/AI.md` - AI integration details