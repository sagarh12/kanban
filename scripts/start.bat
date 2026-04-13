@echo off

REM Start script for Kanban App (Windows)
REM This script builds and starts the Docker container

setlocal enabledelayedexpansion

cd /d "%~dp0.."
set PROJECT_DIR=%cd%

echo ==========================================
echo Kanban Project Management - Start Script
echo ==========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not installed. Please install Docker Desktop for Windows.
    exit /b 1
)

REM Check if docker-compose is available
docker compose version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker Compose is not available. Please install Docker Desktop.
    exit /b 1
)

REM Check for .env file
if not exist ".env" (
    echo Warning: .env file not found. Copying from .env.example...
    if exist ".env.example" (
        copy .env.example .env
        echo Created .env from .env.example
        echo Please edit .env and set OPENROUTER_API_KEY before proceeding.
        exit /b 1
    ) else (
        echo Error: .env.example not found.
        exit /b 1
    )
)

echo Building Docker images...
docker compose build
if errorlevel 1 (
    echo Error: Docker build failed.
    exit /b 1
)

echo.
echo Starting services...
docker compose up -d
if errorlevel 1 (
    echo Error: Failed to start services.
    exit /b 1
)

echo.
echo ==========================================
echo ✓ Services started successfully!
echo ==========================================
echo.
echo Access the app at: http://localhost:3000
echo.
echo To view logs: docker compose logs -f
echo To stop: .\scripts\stop.bat
echo.
