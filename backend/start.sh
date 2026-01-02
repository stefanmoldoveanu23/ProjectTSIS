#!/bin/bash
# Start backend server

cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Start FastAPI server
echo "Starting backend server on http://localhost:8000"
uvicorn main:app --reload --port 8000

