#!/bin/bash

echo "Healthcare Billing AI Automation Agent"
echo "======================================"

# Activate virtual environment
source venv/bin/activate

# Run main script
echo "Running main automation agent..."
python main.py

# Optionally start API server
read -p "Do you want to start the API server? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    echo "Starting FastAPI server..."
    uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
fi