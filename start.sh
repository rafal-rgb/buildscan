#!/bin/bash
# BuildScan — Quick Start
# Run this script to launch the web UI

cd "$(dirname "$0")"

# Create venv if not exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    .venv/bin/pip install -e ".[ui]"
fi

echo ""
echo "🏗️  BuildScan — Construction Drawing Intelligence"
echo "   Opening http://localhost:8501"
echo "   Press Ctrl+C to stop"
echo ""

PYTHONPATH="" PYTHONNOUSERSITE=1 .venv/bin/streamlit run buildscan/ui/app.py \
    --server.port 8501 \
    --server.headless true \
    --browser.gatherUsageStats false
