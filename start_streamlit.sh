#!/bin/bash

echo "🚀 Starting Luxury Sales AI Agent - Streamlit Frontend"
echo "=================================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install Streamlit requirements
echo "📥 Installing Streamlit dependencies..."
pip install -r requirements-streamlit.txt

# Check if backend is running
echo "🔍 Checking backend connection..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is running on http://localhost:8000"
else
    echo "⚠️  Backend is not running. Please start the backend first with:"
    echo "   python backend/main.py"
    echo ""
    echo "   Or use the start script: ./start_level2.sh"
    echo ""
fi

echo ""
echo "🌐 Starting Streamlit frontend..."
echo "   Frontend will be available at: http://localhost:8501"
echo "   Press Ctrl+C to stop the frontend"
echo ""

# Start Streamlit
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0
