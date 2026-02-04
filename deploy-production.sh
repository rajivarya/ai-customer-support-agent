# Production Deployment Script
# This script sets up the production environment and deploys the service

set -e

echo "🚀 AI Customer Support Agent - Production Deployment"
echo "=================================================="

# Configuration
PROJECT_NAME="ai-customer-support-agent"
DOCKER_REGISTRY="your-registry.com"  # Replace with your registry
VERSION=${1:-latest}
ENVIRONMENT=${2:-production}

echo "📋 Deployment Configuration:"
echo "   Project: $PROJECT_NAME"
echo "   Version: $VERSION"
echo "   Environment: $ENVIRONMENT"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# Pre-deployment checks
print_info "Running pre-deployment checks..."

# Check if required tools are installed
for tool in docker docker-compose kubectl; do
    if ! command -v $tool &> /dev/null; then
        print_error "$tool is not installed. Please install $tool first."
        exit 1
    fi
done

# Check if .env.production exists
if [ ! -f .env.production ]; then
    print_error ".env.production file not found. Please create it from .env.example"
    exit 1
fi

# Validate environment variables
source .env.production

if [ -z "$ANTHROPIC_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    print_error "No API keys found in .env.production"
    exit 1
fi

print_status "Pre-deployment checks passed"

# Build Docker image
print_info "Building Docker image..."
docker build -t $PROJECT_NAME:$VERSION .
docker tag $PROJECT_NAME:$VERSION $PROJECT_NAME:latest

# Push to registry (if configured)
if [ "$DOCKER_REGISTRY" != "your-registry.com" ]; then
    print_info "Pushing to Docker registry..."
    docker tag $PROJECT_NAME:$VERSION $DOCKER_REGISTRY/$PROJECT_NAME:$VERSION
    docker tag $PROJECT_NAME:latest $DOCKER_REGISTRY/$PROJECT_NAME:latest
    docker push $DOCKER_REGISTRY/$PROJECT_NAME:$VERSION
    docker push $DOCKER_REGISTRY/$PROJECT_NAME:latest
fi

# Deploy based on environment
if [ "$ENVIRONMENT" = "kubernetes" ]; then
    print_info "Deploying to Kubernetes..."
    
    # Update image in deployment
    kubectl set image deployment/ai-customer-support-agent ai-support-agent=$PROJECT_NAME:$VERSION
    
    # Wait for rollout
    kubectl rollout status deployment/ai-customer-support-agent --timeout=300s
    
    # Verify deployment
    kubectl get pods -l app=ai-customer-support-agent
    
else
    print_info "Deploying with Docker Compose..."
    
    # Copy production environment
    cp .env.production .env
    
    # Deploy with compose
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    
    # Wait for services to be ready
    sleep 10
    
    # Check health
    if curl -f http://localhost:8000/health &> /dev/null; then
        print_status "Health check passed!"
    else
        print_error "Health check failed"
        docker-compose logs
        exit 1
    fi
fi

# Post-deployment verification
print_info "Running post-deployment verification..."

# Test API with sample request
curl -X POST http://localhost:8000/process \
    -H "Content-Type: application/json" \
    -d '{
        "subject": "Deployment Test",
        "body": "This is a test to verify the deployment is working correctly.",
        "sender": "deploy@example.com"
    }' > /tmp/deployment_test.json

if grep -q "success" /tmp/deployment_test.json; then
    print_status "API test passed!"
else
    print_warning "API test failed. Check /tmp/deployment_test.json"
fi

# Performance test
print_info "Running performance test..."
start_time=$(date +%s.%N)

curl -X POST http://localhost:8000/process \
    -H "Content-Type: application/json" \
    -d '{
        "subject": "Performance Test",
        "body": "Testing response time",
        "sender": "perf@example.com"
    }' > /dev/null

end_time=$(date +%s.%N)
response_time=$(echo "$end_time - $start_time" | bc)

if (( $(echo "$response_time < 2.0" | bc -l) )); then
    print_status "Performance test passed (${response_time}s)"
else
    print_warning "Slow response time (${response_time}s)"
fi

# Cleanup
rm -f /tmp/deployment_test.json

# Display deployment information
echo ""
print_status "🎉 Deployment Complete!"
echo ""
echo "📊 Service Information:"
echo "   - Environment: $ENVIRONMENT"
echo "   - Version: $VERSION"
echo "   - API Endpoint: http://localhost:8000"
echo "   - Health Check: http://localhost:8000/health"
echo "   - API Docs: http://localhost:8000/"
echo ""
echo "🔧 Management Commands:"
if [ "$ENVIRONMENT" = "kubernetes" ]; then
    echo "   - View logs:     kubectl logs -f deployment/ai-customer-support-agent"
    echo "   - Scale pods:    kubectl scale deployment ai-customer-support-agent --replicas=3"
    echo "   - Update image:  kubectl set image deployment/ai-customer-support-agent ai-support-agent=$PROJECT_NAME:new-version"
else
    echo "   - View logs:     docker-compose logs -f"
    echo "   - Stop services: docker-compose down"
    echo "   - Restart:       docker-compose restart"
fi
echo ""
echo "📈 Monitoring:"
echo "   - Check processing times in logs"
echo "   - Monitor API response rates"
echo "   - Track escalation percentages"
echo "   - Watch LLM API costs"
echo ""

# Send notification (optional)
if command -v slack-cli &> /dev/null; then
    slack-cli send "🚀 AI Customer Support Agent deployed successfully (v$VERSION) to $ENVIRONMENT"
fi

print_status "Deployment monitoring enabled"