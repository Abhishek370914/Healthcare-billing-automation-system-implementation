import sys
import os
from pathlib import Path
import json

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.agents.billing_automation_agent import BillingAutomationAgent
from src.utils.logger import log

def main():
    log.info("=== Healthcare Billing AI Automation Agent ===")
    
    # Initialize agent
    agent = BillingAutomationAgent()
    
    # Example 1: Process an EOB document
    log.info("\n--- Example 1: Processing EOB Document ---")
    
    # Create a sample EOB file for testing
    sample_eob_path = Path("data/raw/sample_eob.txt")
    sample_eob_path.parent.mkdir(parents=True, exist_ok=True)
    
    sample_eob_content = '''
    EXPLANATION OF BENEFITS
    
    Claim Number: CLM-2024-001234
    Patient Name: John Smith
    Service Date: 01/15/2024
    
    Provider: ABC Medical Center
    
    Billed Amount: ,000.00
    Paid Amount: ,500.00
    Patient Responsibility: .00
    
    Adjustment Code: CO-45
    Denial Reason: Charges exceed fee schedule
    
    Insurance: Blue Cross Blue Shield
    Policy Number: BCBS-123456
    '''
    
    with open(sample_eob_path, 'w') as f:
        f.write(sample_eob_content)
    
    result = agent.process_eob_document(str(sample_eob_path))
    
    print("\nEOB Processing Result:")
    print(json.dumps(result, indent=2, default=str))
    
    # Example 2: Process claim lifecycle
    log.info("\n--- Example 2: Processing Claim Lifecycle ---")
    
    from datetime import datetime
    
    sample_claim = {
        'claim_number': 'CLM-2024-001235',
        'patient_name': 'Jane Doe',
        'provider_name': 'XYZ Hospital',
        'service_date': datetime(2024, 2, 1),
        'billed_amount': 8500.00,
        'paid_amount': 7200.00,
        'status': 'approved',
        'procedure_codes': ['99213', '80053'],
        'diagnosis_codes': ['E11.9']
    }
    
    claim_result = agent.process_claim_lifecycle(sample_claim)
    
    print("\nClaim Processing Result:")
    print(json.dumps(claim_result, indent=2, default=str))
    
    # Example 3: Get denial insights
    log.info("\n--- Example 3: Generating Denial Insights ---")
    
    insights = agent.generate_denial_insights()
    
    print("\nDenial Insights:")
    print(json.dumps(insights, indent=2, default=str))
    
    log.info("\n=== Processing Complete ===")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("\nProcess interrupted by user")
        sys.exit(0)
    except Exception as e:
        log.error(f"Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
