from typing import Dict, Any
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.parsers.document_parser import EOBParser
from src.agents.llm_agent import LLMAgent
from src.vector_db.vector_store import VectorStore
from src.rules_engine.billing_rules import BillingRulesEngine
from src.utils.database import SessionLocal, Claim, EOB, UnderpaymentAlert
from src.utils.logger import log

def serialize_for_json(data: Dict) -> Dict:
    result = {}
    for key, value in data.items():
        if isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, dict):
            result[key] = serialize_for_json(value)
        elif isinstance(value, list):
            result[key] = [item.isoformat() if isinstance(item, datetime) else item for item in value]
        else:
            result[key] = value
    return result

class BillingAutomationAgent:
    def __init__(self):
        self.parser = EOBParser()
        self.llm_agent = LLMAgent()
        self.vector_store = VectorStore()
        self.rules_engine = BillingRulesEngine()
        self.db = SessionLocal()
    
    def process_eob_document(self, file_path: str) -> Dict[str, Any]:
        log.info(f"Starting EOB processing: {file_path}")
        
        try:
            parsed_data = self.parser.parse_eob(file_path)
            log.info("Document parsed successfully")
            
            eob_record = EOB(
                eob_number=parsed_data['structured_data'].get('claim_number', f"EOB_{datetime.now().timestamp()}"),
                document_path=file_path,
                parsed_data=parsed_data['structured_data'],
                extracted_text=parsed_data['text'][:1000],
                processing_status='parsed'
            )
            self.db.add(eob_record)
            self.db.commit()
            
            validation_results = self.rules_engine.validate_claim(parsed_data['structured_data'])
            log.info(f"Rules validation complete: {len(validation_results['flags'])} flags")
            
            llm_analysis = self.llm_agent.analyze_claim(parsed_data['structured_data'])
            log.info("LLM analysis complete")
            
            similar_denials = []
            if 'denial_code' in parsed_data['structured_data']:
                query = f"{parsed_data['structured_data'].get('denial_code')} {parsed_data['structured_data'].get('denial_reason', '')}"
                similar_denials = self.vector_store.search_similar_denials(query)
                log.info(f"Found {len(similar_denials)} similar denial patterns")
            
            underpayment_analysis = None
            if 'billed_amount' in parsed_data['structured_data'] and 'paid_amount' in parsed_data['structured_data']:
                underpayment_analysis = self.llm_agent.detect_underpayment(
                    parsed_data['structured_data'],
                    {
                        'paid_amount': parsed_data['structured_data'].get('paid_amount'),
                        'adjustment_codes': parsed_data.get('eob_data', {}).get('adjustment_codes', [])
                    }
                )
                
                if underpayment_analysis.get('is_underpayment') == 'yes':
                    alert = UnderpaymentAlert(
                        claim_id=eob_record.id,
                        expected_amount=parsed_data['structured_data'].get('billed_amount'),
                        paid_amount=parsed_data['structured_data'].get('paid_amount'),
                        difference=parsed_data['structured_data'].get('billed_amount') - parsed_data['structured_data'].get('paid_amount'),
                        confidence_score=underpayment_analysis.get('confidence_score', 0),
                        ai_reasoning=underpayment_analysis.get('discrepancy_reasoning', '')
                    )
                    self.db.add(alert)
                    self.db.commit()
                    log.warning("Underpayment alert created")
            
            result = {
                'success': True,
                'eob_id': eob_record.id,
                'parsed_data': parsed_data['structured_data'],
                'validation_results': validation_results,
                'llm_analysis': llm_analysis,
                'similar_denials': similar_denials,
                'underpayment_analysis': underpayment_analysis,
                'processing_timestamp': datetime.now().isoformat()
            }
            
            log.info(f"EOB processing complete: {eob_record.id}")
            return result
            
        except Exception as e:
            log.error(f"Error processing EOB: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def process_claim_lifecycle(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        log.info(f"Processing claim lifecycle: {claim_data.get('claim_number')}")
        
        # Convert datetime objects to strings for JSON storage
        json_safe_data = serialize_for_json(claim_data)
        
        claim = self.db.query(Claim).filter(
            Claim.claim_number == claim_data.get('claim_number')
        ).first()
        
        if not claim:
            claim = Claim(
                claim_number=claim_data.get('claim_number'),
                patient_name=claim_data.get('patient_name'),
                provider_name=claim_data.get('provider_name'),
                service_date=claim_data.get('service_date'),
                billed_amount=claim_data.get('billed_amount'),
                paid_amount=claim_data.get('paid_amount', 0),
                status=claim_data.get('status', 'submitted'),
                extra_data=json_safe_data
            )
            self.db.add(claim)
        else:
            claim.paid_amount = claim_data.get('paid_amount', claim.paid_amount)
            claim.status = claim_data.get('status', claim.status)
            claim.denial_reason = claim_data.get('denial_reason', claim.denial_reason)
            claim.updated_at = datetime.now()
        
        self.db.commit()
        
        self.vector_store.add_claim(
            claim_id=str(claim.id),
            claim_data=json_safe_data
        )
        
        return {
            'claim_id': claim.id,
            'status': claim.status,
            'updated_at': claim.updated_at.isoformat()
        }
    
    def generate_denial_insights(self) -> Dict[str, Any]:
        denials = self.db.query(Claim).filter(Claim.status == 'denied').all()
        
        denial_stats = {
            'total_denials': len(denials),
            'top_reasons': {},
            'total_denied_amount': 0
        }
        
        for denial in denials:
            reason = denial.denial_reason or 'Unknown'
            denial_stats['top_reasons'][reason] = denial_stats['top_reasons'].get(reason, 0) + 1
            denial_stats['total_denied_amount'] += denial.billed_amount or 0
        
        denial_stats['top_reasons'] = dict(
            sorted(denial_stats['top_reasons'].items(), key=lambda x: x[1], reverse=True)[:10]
        )
        
        log.info(f"Generated denial insights: {denial_stats['total_denials']} denials analyzed")
        return denial_stats
    
    def __del__(self):
        self.db.close()
