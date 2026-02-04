#!/bin/bash

# Final Deployment Verification Script
# This script performs comprehensive testing of the deployed system

set -e

echo "🧪 AI Customer Support Agent - Deployment Verification"
echo "===================================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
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

# Configuration
API_BASE="http://localhost:8000"
TEST_RESULTS=()

# Test functions
test_health() {
    print_info "Testing health endpoint..."
    
    if curl -f -s "$API_BASE/health" > /dev/null; then
        print_status "Health check passed"
        TEST_RESULTS+=("health:PASS")
    else
        print_error "Health check failed"
        TEST_RESULTS+=("health:FAIL")
    fi
}

test_stats() {
    print_info "Testing stats endpoint..."
    
    if curl -f -s "$API_BASE/stats" > /dev/null; then
        print_status "Stats endpoint working"
        TEST_RESULTS+=("stats:PASS")
    else
        print_error "Stats endpoint failed"
        TEST_RESULTS+=("stats:FAIL")
    fi
}

test_single_email() {
    print_info "Testing single email processing..."
    
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "Test Email Processing",
            "body": "This is a test email to verify the AI customer support agent is working correctly.",
            "sender": "test@example.com"
        }')
    
    if echo "$response" | grep -q "success.*true"; then
        print_status "Single email processing passed"
        TEST_RESULTS+=("single_email:PASS")
        
        # Extract processing time
        processing_time=$(echo "$response" | grep -o '"processing_time_ms":[0-9.]*' | cut -d':' -f2)
        print_info "Processing time: ${processing_time}ms"
    else
        print_error "Single email processing failed"
        TEST_RESULTS+=("single_email:FAIL")
        echo "Response: $response"
    fi
}

test_batch_processing() {
    print_info "Testing batch email processing..."
    
    response=$(curl -s -X POST "$API_BASE/batch_process" \
        -H "Content-Type: application/json" \
        -d '{
            "emails": [
                {
                    "subject": "Batch Test 1",
                    "body": "First test email in batch"
                },
                {
                    "subject": "Batch Test 2", 
                    "body": "Second test email in batch"
                }
            ]
        }')
    
    if echo "$response" | grep -q "processed.*2"; then
        print_status "Batch processing passed"
        TEST_RESULTS+=("batch:PASS")
    else
        print_error "Batch processing failed"
        TEST_RESULTS+=("batch:FAIL")
        echo "Response: $response"
    fi
}

test_urgency_classification() {
    print_info "Testing urgency classification..."
    
    # Test high urgency
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "URGENT: System Down",
            "body": "Our entire system is down and we need immediate help!",
            "sender": "urgent@example.com"
        }')
    
    if echo "$response" | grep -q '"urgency":"high"'; then
        print_status "High urgency classification working"
        TEST_RESULTS+=("urgency_high:PASS")
    else
        print_error "High urgency classification failed"
        TEST_RESULTS+=("urgency_high:FAIL")
    fi
    
    # Test low urgency
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "Feature Request",
            "body": "Would be nice to have a dark mode feature",
            "sender": "suggestion@example.com"
        }')
    
    if echo "$response" | grep -q '"urgency":"low"'; then
        print_status "Low urgency classification working"
        TEST_RESULTS+=("urgency_low:PASS")
    else
        print_error "Low urgency classification failed"
        TEST_RESULTS+=("urgency_low:FAIL")
    fi
}

test_topic_classification() {
    print_info "Testing topic classification..."
    
    # Test billing topic
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "Billing Question",
            "body": "I was charged twice for my subscription",
            "sender": "billing@example.com"
        }')
    
    if echo "$response" | grep -q '"topic":"billing"'; then
        print_status "Billing topic classification working"
        TEST_RESULTS+=("topic_billing:PASS")
    else
        print_error "Billing topic classification failed"
        TEST_RESULTS+=("topic_billing:FAIL")
    fi
}

test_escalation_logic() {
    print_info "Testing escalation logic..."
    
    # Test high urgency billing (should escalate)
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "URGENT: Double Charged",
            "body": "I was charged twice and need immediate refund!",
            "sender": "urgent@example.com"
        }')
    
    if echo "$response" | grep -q '"action":"escalate_to_human"'; then
        print_status "Escalation logic working"
        TEST_RESULTS+=("escalation:PASS")
    else
        print_error "Escalation logic failed"
        TEST_RESULTS+=("escalation:FAIL")
    fi
}

test_response_quality() {
    print_info "Testing response quality..."
    
    response=$(curl -s -X POST "$API_BASE/process" \
        -H "Content-Type: application/json" \
        -d '{
            "subject": "Password Help",
            "body": "I forgot my password and need to reset it",
            "sender": "user@example.com"
        }')
    
    # Check if response contains relevant content
    if echo "$response" | grep -q '"draft"' && 
       echo "$response" | grep -q '"tone"' &&
       echo "$response" | grep -q "password\|reset\|login"; then
        print_status "Response quality check passed"
        TEST_RESULTS+=("response_quality:PASS")
    else
        print_error "Response quality check failed"
        TEST_RESULTS+=("response_quality:FAIL")
    fi
}

test_performance() {
    print_info "Testing performance..."
    
    total_time=0
    iterations=5
    
    for i in $(seq 1 $iterations); do
        start_time=$(date +%s.%N)
        
        curl -s -X POST "$API_BASE/process" \
            -H "Content-Type: application/json" \
            -d '{
                "subject": "Performance Test '$i'",
                "body": "Testing response time",
                "sender": "perf'$i'@example.com"
            }' > /dev/null
        
        end_time=$(date +%s.%N)
        iteration_time=$(echo "$end_time - $start_time" | bc)
        total_time=$(echo "$total_time + $iteration_time" | bc)
    done
    
    avg_time=$(echo "scale=2; $total_time / $iterations" | bc)
    
    if (( $(echo "$avg_time < 2.0" | bc -l) )); then
        print_status "Performance test passed (avg: ${avg_time}s)"
        TEST_RESULTS+=("performance:PASS")
    else
        print_warning "Performance test slow (avg: ${avg_time}s)"
        TEST_RESULTS+=("performance:WARN")
    fi
}

# Run all tests
echo "🚀 Starting comprehensive deployment verification..."
echo ""

test_health
test_stats
test_single_email
test_batch_processing
test_urgency_classification
test_topic_classification
test_escalation_logic
test_response_quality
test_performance

# Generate report
echo ""
echo "📊 Test Results Summary"
echo "====================="

passed=0
failed=0
warnings=0

for result in "${TEST_RESULTS[@]}"; do
    test_name=$(echo "$result" | cut -d':' -f1)
    status=$(echo "$result" | cut -d':' -f2)
    
    case $status in
        "PASS")
            echo -e "${GREEN}✅ $test_name${NC}"
            ((passed++))
            ;;
        "FAIL")
            echo -e "${RED}❌ $test_name${NC}"
            ((failed++))
            ;;
        "WARN")
            echo -e "${YELLOW}⚠️  $test_name${NC}"
            ((warnings++))
            ;;
    esac
done

total=$((passed + failed + warnings))
echo ""
echo "Total Tests: $total"
echo -e "Passed: ${GREEN}$passed${NC}"
echo -e "Failed: ${RED}$failed${NC}"
echo -e "Warnings: ${YELLOW}$warnings${NC}"

# Final verdict
if [ $failed -eq 0 ]; then
    echo ""
    print_status "🎉 Deployment verification PASSED!"
    echo "The AI Customer Support Agent is ready for production."
    exit 0
else
    echo ""
    print_error "❌ Deployment verification FAILED!"
    echo "Please address the failing tests before going to production."
    exit 1
fi