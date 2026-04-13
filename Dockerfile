# Build frontend
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

# Copy frontend code
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Backend stage
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (including curl for health checks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy backend files
COPY backend/requirements.txt ./
RUN uv pip install --system -r requirements.txt

# Copy backend source
COPY backend/ ./

# Copy built frontend static files to backend static directory
# Next.js with output: 'export' creates an 'out' directory
RUN mkdir -p static
COPY --from=frontend-builder /app/frontend/out static/

# Copy .env (or .env.example if .env doesn't exist)
COPY .env ./
COPY .env.example ./

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# Run backend
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
