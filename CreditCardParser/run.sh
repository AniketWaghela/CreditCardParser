#!/bin/bash
# Quick launch script for the Credit Card Statement Parser

echo "🚀 Starting Credit Card Statement Parser..."
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ Error: uv is not installed"
    echo ""
    echo "Install uv with:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo ""
    exit 1
fi

# Run the Streamlit app
uv run streamlit run app.py
