from typing import Dict, Any
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.utils.logger import log

class BillingRulesEngine:
    def __init__(self):
        self.rules = self._load_rules()
    
    def _load_rules(self) -> Dict[str, Any]:
        return {
            'timely_filing': {'max_days': 90, 'description': 'Claims must be filed within 90 days of service'},
            'duplicate_claim': {'lookback_days': 365, 'description': 'Check for duplicate claims in past year'},
            'underpayment_threshold': {'percentage': 0.10, 'description': 'Flag if payment is 10% less than expected'},
            'high_value_claim': {'amount': 10000, 'description': 'Flag claims over dollar,000 for review'}
        }
    
    def validate_timely_filing(self, service_date: datetime, submission_date: datetime) -> Dict[str, Any]:
        max_days = self.rules['timely_filing']['max_days']
        days_diff = (submission_date - service_date).days
        is_valid = days_diff <= max_days
        
        return {
            'rule': 'timely_filing',
            'is_valid': is_valid,
            'days_elapsed': days_diff,
            'max_allowed': max_days,
            'message': f"Claim filed {days_diff} days after service (max: {max_days} days)"
        }
    
    def check_underpayment(self, expected_amount: float, paid_amount: float) -> Dict[str, Any]:
        if expected_amount == 0:
            return {'is_underpayment': False, 'reason': 'No expected amount'}
        
        variance_percentage = (expected_amount - paid_amount) / expected_amount
        threshold = self.rules['underpayment_threshold']['percentage']
        is_underpayment = variance_percentage > threshold
        
        return {
            'rule': 'underpayment_check',
            'is_underpayment': is_underpayment,
            'expected_amount': expected_amount,
            'paid_amount': paid_amount,
            'variance_percentage': variance_percentage,
            'threshold': threshold,
            'underpayment_amount': expected_amount - paid_amount if is_underpayment else 0,
            'message': f"Payment variance: {variance_percentage:.2%} (threshold: {threshold:.2%})"
        }
    
    def flag_high_value_claim(self, billed_amount: float) -> Dict[str, Any]:
        threshold = self.rules['high_value_claim']['amount']
        is_high_value = billed_amount > threshold
        
        return {
            'rule': 'high_value_claim',
            'is_flagged': is_high_value,
            'amount': billed_amount,
            'threshold': threshold,
            'message': f"High value claim: dollar" if is_high_value else "Normal value claim"
        }
    
    def validate_claim(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        results = {
            'claim_id': claim_data.get('claim_number'),
            'validations': [],
            'flags': [],
            'is_valid': True
        }
        
        if 'service_date' in claim_data and 'submission_date' in claim_data:
            timely_result = self.validate_timely_filing(claim_data['service_date'], claim_data['submission_date'])
            results['validations'].append(timely_result)
            if not timely_result['is_valid']:
                results['is_valid'] = False
                results['flags'].append('timely_filing_violation')
        
        if 'expected_amount' in claim_data and 'paid_amount' in claim_data:
            underpayment_result = self.check_underpayment(claim_data['expected_amount'], claim_data['paid_amount'])
            results['validations'].append(underpayment_result)
            if underpayment_result['is_underpayment']:
                results['flags'].append('potential_underpayment')
        
        if 'billed_amount' in claim_data:
            high_value_result = self.flag_high_value_claim(claim_data['billed_amount'])
            results['validations'].append(high_value_result)
            if high_value_result['is_flagged']:
                results['flags'].append('high_value_review')
        
        log.info(f"Validation complete for claim {claim_data.get('claim_number')}: {len(results['flags'])} flags")
        
        return results
