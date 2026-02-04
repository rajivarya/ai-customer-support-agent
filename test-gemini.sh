#!/bin/bash

# Quick Gemini Setup Test Script
echo "🚀 Testing Gemini API Setup for AI Customer Support Agent"
echo "======================================================="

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

# Check if .env exists
if [ ! -f .env ]; then
    print_error ".env file not found. Please create it first."
    exit 1
fi

# Load environment variables
source .env

# Check if Gemini API key is configured
if [ -z "$GEMINI_API_KEY" ] || [ "$GEMINI_API_KEY" = "your_gemini_api_key_here" ]; then
    print_warning "Please update GEMINI_API_KEY in .env file with your actual Gemini API key"
    echo "Get your API key from: https://makersuite.google.com/app/apikey"
    exit 1
fi

print_status "Environment configuration found"

# Check if required packages are installed
echo "📦 Checking dependencies..."

python3 -c "import google.generativeai" 2>/dev/null
if [ $? -eq 0 ]; then
    print_status "google-generativeai package installed"
else
    print_warning "google-generativeai package not found"
    echo "Installing: pip install google-generativeai"
    pip install google-generativeai
fi

# Test basic Gemini API connection
echo "🔗 Testing Gemini API connection..."

python3 -c "
import os
import sys
sys.path.insert(0, '.')

try:
    import google.generativeai as genai
    
    # Configure API
    genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
    
    # Test with a simple generation
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content('Hello, this is a test.')
    
    print('✅ Gemini API connection successful!')
    print(f'Response: {response.text[:100]}...')
    
except Exception as e:
    print(f'❌ Gemini API connection failed: {e}')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    print_status "Gemini API test passed!"
else
    print_error "Gemini API test failed"
    exit 1
fi

# Test the AI Customer Support Agent with Gemini
echo "🤖 Testing AI Customer Support Agent with Gemini..."

python3 -c "
import sys
import os
sys.path.insert(0, '.')

try:
    from src.main import CustomerSupportAgent
    from src.models.email import IncomingEmail
    
    # Initialize agent with Gemini
    agent = CustomerSupportAgent(llm_provider='gemini')
    
    # Create test email
    email = IncomingEmail(
        subject='Test Email',
        body='This is a test email to verify Gemini integration is working.',
        sender='test@example.com'
    )
    
    # Process email
    result = agent.process_email(email)
    
    print('✅ AI Customer Support Agent working with Gemini!')
    print(f'Urgency: {result.urgency.value}')
    print(f'Topic: {result.topic.value}')
    print(f'Decision: {result.decision.value}')
    print(f'Processing time: {result.processing_time_ms:.2f}ms')
    
except Exception as e:
    print(f'❌ AI Customer Support Agent test failed: {e}')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    print_status "AI Customer Support Agent test passed!"
else
    print_error "AI Customer Support Agent test failed"
    exit 1
fi

echo ""
print_status "🎉 Gemini setup verification complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Your .env file is configured for Gemini"
echo "2. Run: python src/main.py --provider gemini --subject 'Test' --body 'Testing'"
echo "3. Or start the web server: python deploy/web_server.py"
echo "4. Visit: http://localhost:8000 for API interface"
echo ""
echo "🚀 Your AI Customer Support Agent is ready with Gemini!"