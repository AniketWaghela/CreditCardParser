#!/bin/bash
# Development helper script

case "$1" in
    "run")
        echo "🚀 Starting Streamlit app..."
        uv run streamlit run app.py
        ;;
    "test")
        echo "🧪 Running parser tests..."
        uv run python test_parser.py
        ;;
    "generate")
        echo "📄 Generating sample PDFs..."
        uv run python generate_sample_pdfs.py
        ;;
    "setup")
        echo "⚙️  Setting up project..."
        uv sync
        echo "✅ Setup complete!"
        ;;
    "clean")
        echo "🧹 Cleaning up..."
        rm -rf .venv __pycache__ **/__pycache__ test_statements/*.pdf
        echo "✅ Cleaned!"
        ;;
    *)
        echo "Credit Card Parser - Development Commands"
        echo ""
        echo "Usage: ./dev.sh [command]"
        echo ""
        echo "Commands:"
        echo "  run       - Start the Streamlit app"
        echo "  test      - Run parser tests"
        echo "  generate  - Generate sample PDFs"
        echo "  setup     - Install dependencies"
        echo "  clean     - Remove generated files"
        echo ""
        echo "Examples:"
        echo "  ./dev.sh run"
        echo "  ./dev.sh test"
        ;;
esac
