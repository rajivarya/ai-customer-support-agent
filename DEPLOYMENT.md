# Deployment Guide

## 🚀 Quick Deployment Options

### Option 1: Docker Compose (Recommended for Development/Testing)

```bash
# 1. Clone and navigate to project
git clone <repository-url>
cd ai-customer-support-agent

# 2. Set up environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run deployment script
./deploy.sh
```

### Option 2: Manual Docker Deployment

```bash
# Build image
docker build -t ai-customer-support-agent .

# Run container
docker run -d \
  --name ai-support-agent \
  -p 8000:8000 \
  --env-file .env \
  ai-customer-support-agent
```

### Option 3: Kubernetes (Production)

```bash
# Deploy to Kubernetes
./deploy-k8s.sh

# Or manually:
kubectl apply -f k8s-deployment.yaml
```

## 📋 Prerequisites

### Required
- **Docker** (v20.0+)
- **Docker Compose** (v2.0+)
- **API Keys**: Anthropic Claude or OpenAI GPT

### Optional
- **Kubernetes** (for production deployment)
- **kubectl** (for K8s management)

## 🔧 Configuration

### Environment Variables

Create `.env` file with:

```bash
# LLM Provider (choose one)
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_anthropic_key_here
# OR
LLM_PROVIDER=openai  
OPENAI_API_KEY=your_openai_key_here

# Application Settings
LOG_LEVEL=INFO
ENABLE_EMBEDDINGS=false
MAX_KB_ARTICLES=3
```

### Knowledge Base Customization

Edit `config/knowledge_base.json` to add your support articles:

```json
{
  "articles": [
    {
      "id": "custom_001",
      "topic": "your_topic",
      "title": "Your Support Article",
      "content": "Step-by-step instructions...",
      "keywords": ["keyword1", "keyword2"]
    }
  ]
}
```

## 🌐 API Endpoints

Once deployed, the service provides these endpoints:

### Health Check
```bash
GET /health
```

### Process Single Email
```bash
POST /process
Content-Type: application/json

{
  "subject": "Password Reset Help",
  "body": "I forgot my password...",
  "sender": "user@example.com"
}
```

### Batch Process Emails
```bash
POST /batch_process
Content-Type: application/json

{
  "emails": [
    {
      "subject": "Issue 1",
      "body": "Description 1"
    },
    {
      "subject": "Issue 2", 
      "body": "Description 2"
    }
  ]
}
```

### Service Statistics
```bash
GET /stats
```

## 📊 Monitoring

### Health Monitoring

```bash
# Check service health
curl http://localhost:8000/health

# View service stats
curl http://localhost:8000/stats
```

### Log Monitoring

```bash
# Docker Compose logs
docker-compose logs -f ai-support-agent

# Kubernetes logs
kubectl logs -f deployment/ai-customer-support-agent
```

### Performance Metrics

Monitor these key metrics:
- **Processing Time**: Target < 2 seconds per email
- **Escalation Rate**: Target < 30% auto-reply
- **API Response Time**: Target < 500ms
- **Error Rate**: Target < 1%

## 🔒 Security

### API Key Security
- Store API keys in environment variables only
- Use Kubernetes secrets for production
- Rotate keys regularly
- Monitor API usage and costs

### Network Security
- Use HTTPS in production
- Implement rate limiting
- Add authentication if needed
- Monitor for abuse

## 🚀 Production Best Practices

### Scaling

```bash
# Docker Compose scaling
docker-compose up --scale ai-support-agent=3

# Kubernetes scaling
kubectl scale deployment ai-customer-support-agent --replicas=3
```

### Resource Limits

```yaml
# Kubernetes resource limits
resources:
  requests:
    memory: "512Mi"
    cpu: "250m"
  limits:
    memory: "1Gi" 
    cpu: "500m"
```

### Load Balancing

- Use Kubernetes LoadBalancer service
- Configure health checks
- Implement circuit breakers
- Monitor pod health

## 🔄 CI/CD Integration

### GitHub Actions Example

```yaml
name: Deploy AI Support Agent

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Deploy to Kubernetes
      run: |
        kubectl apply -f k8s-deployment.yaml
```

## 🐛 Troubleshooting

### Common Issues

**1. Service won't start**
```bash
# Check logs
docker-compose logs ai-support-agent

# Common fix: Missing API keys in .env
```

**2. Health check fails**
```bash
# Verify API keys are valid
curl -H "Authorization: Bearer $API_KEY" https://api.anthropic.com/v1/messages

# Check network connectivity
curl http://localhost:8000/health
```

**3. Slow processing**
```bash
# Check LLM provider status
# Monitor API rate limits
# Consider enabling embeddings for faster retrieval
```

**4. Memory issues**
```bash
# Increase memory limits
# Monitor memory usage
# Consider reducing batch sizes
```

### Debug Mode

Enable debug logging:
```bash
# Set in .env
LOG_LEVEL=DEBUG
DEBUG=true

# Or pass as environment variable
docker run -e LOG_LEVEL=DEBUG ai-customer-support-agent
```

## 📈 Performance Optimization

### Caching
- Enable Redis for response caching
- Cache knowledge base embeddings
- Implement API response caching

### Database Optimization
- Index knowledge base efficiently
- Use connection pooling
- Monitor query performance

### LLM Optimization
- Use appropriate model sizes
- Implement request batching
- Monitor token usage

## 🎯 Success Metrics

Track these KPIs:
- **Response Quality**: Customer satisfaction scores
- **Processing Speed**: Average time per email
- **Escalation Accuracy**: Human agent satisfaction
- **Cost Efficiency**: LLM API costs per resolution
- **System Uptime**: Service availability percentage

## 📞 Support

For deployment issues:
1. Check logs for error messages
2. Verify environment configuration
3. Test API key validity
4. Review resource utilization
5. Check network connectivity

---

**🎉 Your AI Customer Support Agent is now ready for production!**