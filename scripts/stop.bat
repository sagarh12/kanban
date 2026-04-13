@echo off

REM Stop script for Kanban App (Windows)
REM This script stops the Docker container

setlocal enabledelayedexpansion

cd /d "%~dp0.."
set PROJECT_DIR=%cd%

echo ==========================================
echo Kanban Project Management - Stop Script
echo ==========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not installed.
    exit /b 1
)

echo Stopping services...
docker compose down
if errorlevel 1 (
    echo Error: Failed to stop services.
    exit /b 1
)

echo.
echo ==========================================
echo ✓ Services stopped successfully!
echo ==========================================
echo.
echo Database data is preserved in volumes.
echo To start again: .\scripts\start.bat
echo.
