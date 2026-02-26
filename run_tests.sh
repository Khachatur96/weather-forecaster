#!/bin/bash
# Quick test runner script

echo "=== Running Weather API Tests ==="
echo ""

# Activate virtual environment
source .venv/bin/activate

# Run tests
echo "Running pytest..."
pytest tests/ -v --cov=app --cov-report=term-missing

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "✓ All tests passed!"
else
    echo ""
    echo "✗ Some tests failed!"
    exit 1
fi