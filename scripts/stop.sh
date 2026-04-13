#!/bin/bash

# Stop script for Kanban App (macOS/Linux)
# This script stops the Docker container

set -e

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"
cd "$PROJECT_DIR"

echo "=========================================="
echo "Kanban Project Management - Stop Script"
echo "=========================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed."
    exit 1
fi

echo "Stopping services..."
docker compose down

echo ""
echo "=========================================="
echo "✓ Services stopped successfully!"
echo "=========================================="
echo ""
echo "Database data is preserved in volumes."
echo "To start again: ./scripts/start.sh"
echo ""
