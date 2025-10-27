#!/bin/bash
# Quick launcher for Marcus AI Internal Dashboard

echo "🏛️ Marcus Aurelius AI - Internal Dashboard"
echo "=========================================="
echo ""
echo "Starting Streamlit dashboard..."
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the dashboard
streamlit run tools/internal_dashboard.py

# Deactivate venv on exit
if [ -d "venv" ]; then
    deactivate
fi

