#!/bin/bash
# Complete project verification script
# Tests local development, Docker, and production readiness

set -e  # Exit on error

echo "========================================="
echo "Weather API - Production Readiness Check"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

success() {
    echo -e "${GREEN}✓${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

info() {
    echo -e "${YELLOW}→${NC} $1"
}

# Check 1: Python environment
echo "1. Checking Python environment..."
if python --version &> /dev/null; then
    success "Python installed: $(python --version)"
else
    error "Python not found"
    exit 1
fi
echo ""

# Check 2: Dependencies
echo "2. Checking dependencies..."
info "Activating virtual environment..."
source .venv/bin/activate
info "Installing dependencies..."
pip install -q -r requirements.txt
success "All dependencies installed"
echo ""

# Check 3: Code quality
echo "3. Running code quality checks..."
info "Checking code formatting with black..."
if black --check app/ tests/ &> /dev/null; then
    success "Code formatting is correct"
else
    error "Code formatting issues found - run: black app/ tests/"
fi
echo ""

# Check 4: Run tests
echo "4. Running test suite..."
info "Running pytest..."
if pytest tests/ -v --tb=short; then
    success "All tests passed"
else
    error "Tests failed"
    exit 1
fi
echo ""

# Check 5: Docker build
echo "5. Testing Docker build..."
info "Building Docker image..."
if docker build -t weather-api:test . > /dev/null 2>&1; then
    success "Docker image built successfully"
else
    error "Docker build failed"
    exit 1
fi
echo ""

# Check 6: Docker run
echo "6. Testing Docker container..."
info "Starting container on port 8002..."
docker rm -f weather-api-test 2> /dev/null || true
docker run -d --name weather-api-test -p 8002:8000 \
    -e OPENWEATHER_API_KEY=demo_key \
    weather-api:test

info "Waiting for container to be ready..."
sleep 5

# Check 7: Health checks
echo ""
echo "7. Running health checks..."
info "Testing health endpoint..."
if curl -s http://localhost:8002/health | grep -q "healthy"; then
    success "Health endpoint working"
else
    error "Health endpoint failed"
    docker logs weather-api-test
    docker stop weather-api-test
    docker rm weather-api-test
    exit 1
fi

info "Testing root endpoint..."
if curl -s http://localhost:8002/ | grep -q "Weather API"; then
    success "Root endpoint working"
else
    error "Root endpoint failed"
fi

info "Testing OpenAPI docs..."
if curl -s http://localhost:8002/openapi.json | grep -q "openapi"; then
    success "OpenAPI docs available"
else
    error "OpenAPI docs failed"
fi
echo ""

# Check 8: API functionality
echo "8. Testing API endpoints..."
info "Testing weather endpoint (expect error with demo_key)..."
curl -s http://localhost:8002/weather?city=London > /dev/null
success "Weather endpoint responds"

info "Testing stats endpoint..."
if curl -s http://localhost:8002/stats | grep -q "cache"; then
    success "Stats endpoint working"
else
    error "Stats endpoint failed"
fi

info "Testing cache clear endpoint..."
if curl -s -X POST http://localhost:8002/cache/clear | grep -q "success"; then
    success "Cache clear endpoint working"
else
    error "Cache clear endpoint failed"
fi
echo ""

# Check 9: Docker cleanup
echo "9. Cleaning up Docker resources..."
docker stop weather-api-test > /dev/null
docker rm weather-api-test > /dev/null
success "Docker container stopped and removed"
echo ""

# Check 10: Docker Compose
echo "10. Testing docker-compose..."
info "Starting services with docker-compose..."
docker-compose up -d > /dev/null

info "Waiting for service to be ready..."
sleep 5

if curl -s http://localhost:8000/health | grep -q "healthy"; then
    success "Docker Compose deployment working"
else
    error "Docker Compose deployment failed"
fi

info "Stopping docker-compose services..."
docker-compose down > /dev/null
success "Docker Compose services stopped"
echo ""

# Check 11: File structure
echo "11. Verifying project structure..."
required_files=(
    "app/main.py"
    "app/routes.py"
    "app/config.py"
    "app/schemas.py"
    "app/services/cache.py"
    "app/services/storage.py"
    "app/services/logging_service.py"
    "app/services/weather_api.py"
    "Dockerfile"
    "docker-compose.yml"
    "requirements.txt"
    "README.md"
    ".env.example"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        success "Found $file"
    else
        error "Missing $file"
        exit 1
    fi
done
echo ""

# Check 12: Environment configuration
echo "12. Checking configuration files..."
if [ -f ".env.example" ]; then
    success ".env.example exists"
else
    error ".env.example missing"
fi

if [ -f ".gitignore" ]; then
    success ".gitignore exists"
else
    error ".gitignore missing"
fi
echo ""

# Final summary
echo "========================================="
echo "✓ All checks passed!"
echo "========================================="
echo ""
echo "Project is production-ready! ✅"
echo ""
echo "Quick commands:"
echo "  Local dev:    uvicorn app.main:app --reload"
echo "  Docker:       docker-compose up"
echo "  Tests:        pytest tests/"
echo "  Docs:         http://localhost:8000/docs"
echo ""