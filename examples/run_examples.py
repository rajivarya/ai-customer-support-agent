"""
Run all sample emails through the support agent and save results.
"""
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main import CustomerSupportAgent
from src.models.email import IncomingEmail

def main():
    """Process all sample emails and save results"""
    
    # Load sample emails
    with open("examples/sample_emails.json", 'r') as f:
        data = json.load(f)
    
    # Initialize agent
    print("Initializing Customer Support Agent...")
    agent = CustomerSupportAgent(llm_provider="anthropic")
    
    # Process each email
    results = []
    for email_data in data['emails']:
        print(f"\n{'='*80}")
        print(f"Processing: {email_data['subject']}")
        print('='*80)
        
        incoming_email = IncomingEmail(**email_data)
        result = agent.process_email(incoming_email)
        
        # Print summary
        print(f"\nUrgency: {result.urgency.value} ({result.urgency_confidence:.0%})")
        print(f"Topic: {result.topic.value} ({result.topic_confidence:.0%})")
        print(f"Decision: {result.decision.value}")
        print(f"Follow-up: {result.followup_action.value}")
        
        # Convert to dict for JSON serialization
        result_dict = result.model_dump()
        results.append(result_dict)
    
    # Save results
    output_dir = Path("output/results")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"results_{timestamp}.json"
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n\nResults saved to: {output_file}")

if __name__ == "__main__":
    main()