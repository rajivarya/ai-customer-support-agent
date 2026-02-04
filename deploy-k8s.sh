#!/bin/bash

# Kubernetes Deployment Script for AI Customer Support Agent

set -e

echo "🚀 Deploying AI Customer Support Agent to Kubernetes..."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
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

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    print_error "kubectl is not installed. Please install kubectl first."
    exit 1
fi

# Check if Docker is available for building
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Build Docker image
print_status "Building Docker image..."
docker build -t ai-customer-support-agent:latest .

# Tag for registry (replace with your registry)
# docker tag ai-customer-support-agent:latest your-registry/ai-customer-support-agent:latest

# Push to registry (uncomment and modify)
# docker push your-registry/ai-customer-support-agent:latest

# Update secrets with actual API keys
print_warning "Please update the k8s-deployment.yaml with your actual API keys:"
echo "1. Encode your Anthropic API key: echo -n 'your_key' | base64"
echo "2. Encode your OpenAI API key: echo -n 'your_key' | base64"
echo "3. Update the anthropic-api-key and openai-api-key fields in k8s-deployment.yaml"
read -p "Press Enter after updating the secrets..."

# Deploy to Kubernetes
print_status "Applying Kubernetes configuration..."
kubectl apply -f k8s-deployment.yaml

# Wait for deployment
print_status "Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/ai-customer-support-agent

# Check deployment status
print_status "Checking deployment status..."
kubectl get pods -l app=ai-customer-support-agent

# Get service URL
SERVICE_URL=$(kubectl get service ai-customer-support-service -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
if [ -n "$SERVICE_URL" ]; then
    print_status "Service is available at: http://$SERVICE_URL"
else
    print_warning "LoadBalancer IP not available yet. Check with: kubectl get service ai-customer-support-service"
fi

# Test the deployment
print_status "Testing deployment..."
kubectl port-forward service/ai-customer-support-service 8000:80 &
PORT_FORWARD_PID=$!

sleep 5

if curl -f http://localhost:8000/health &> /dev/null; then
    print_status "Health check passed!"
else
    print_error "Health check failed"
fi

# Clean up port forward
kill $PORT_FORWARD_PID 2>/dev/null || true

print_status "Kubernetes deployment complete!"
echo ""
echo "🔧 Useful Commands:"
echo "   - View logs:     kubectl logs -f deployment/ai-customer-support-agent"
echo "   - Scale pods:    kubectl scale deployment ai-customer-support-agent --replicas=3"
echo "   - Update image:  kubectl set image deployment/ai-customer-support-agent ai-support-agent=ai-customer-support-agent:v2"
echo "   - Delete deployment: kubectl delete -f k8s-deployment.yaml"