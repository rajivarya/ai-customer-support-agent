#!/bin/bash

# AI Customer Support Agent - Deployment Script
# This script handles the complete deployment process

set -e  # Exit on any error

echo "🚀 Starting AI Customer Support Agent Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    print_warning ".env file not found. Creating from template..."
    cp .env.example .env
    print_warning "Please edit .env file with your API keys before continuing!"
    read -p "Press Enter after you've configured the .env file..."
fi

# Validate .env file has required keys
if ! grep -q "ANTHROPIC_API_KEY\|OPENAI_API_KEY" .env; then
    print_error "No API keys found in .env file. Please configure your LLM provider."
    exit 1
fi

print_info "Building Docker images..."

# Build the Docker image
docker-compose build

print_status "Docker images built successfully!"

print_info "Starting services..."

# Start the services
docker-compose up -d

print_status "Services started successfully!"

# Wait for services to be ready
print_info "Waiting for services to initialize..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    print_status "Services are running!"
else
    print_error "Services failed to start. Check logs with: docker-compose logs"
    exit 1
fi

# Health check
print_info "Performing health check..."

if curl -f http://localhost:8000/health &> /dev/null; then
    print_status "Health check passed!"
else
    print_warning "Health check failed. Check logs with: docker-compose logs"
fi

# Test the API with a sample request
print_info "Testing API with sample request..."

curl -X POST http://localhost:8000/process \
    -H "Content-Type: application/json" \
    -d '{
        "subject": "Test Deployment",
        "body": "This is a test to verify the deployment is working correctly.",
        "sender": "test@example.com"
    }' > /tmp/api_test.json 2>&1

if grep -q "success" /tmp/api_test.json; then
    print_status "API test passed!"
else
    print_warning "API test failed. Check response in /tmp/api_test.json"
fi

# Show service status
echo ""
print_info "Service Status:"
docker-compose ps

echo ""
print_info "🎉 Deployment Complete!"
echo ""
echo "📊 Service URLs:"
echo "   - API Health: http://localhost:8000/health"
echo "   - API Docs:   http://localhost:8000/"
echo "   - Stats:      http://localhost:8000/stats"
echo ""
echo "🔧 Useful Commands:"
echo "   - View logs:     docker-compose logs -f"
echo "   - Stop services: docker-compose down"
echo "   - Restart:       docker-compose restart"
echo "   - Shell access:  docker-compose exec ai-support-agent bash"
echo ""
echo "📈 Monitoring:"
echo "   - Check logs for processing times"
echo "   - Monitor API response times"
echo "   - Track escalation rates"
echo ""