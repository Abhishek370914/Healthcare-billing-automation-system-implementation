from openai import OpenAI
from typing import Dict, Any, List
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.config import settings
from src.utils.logger import log

class LLMAgent:
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model
    
    def analyze_claim(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        prompt = f'''
        Analyze the following healthcare claim for potential issues:
        
        Claim Data:
        {json.dumps(claim_data, indent=2)}
        
        Please provide:
        1. Potential denial reasons
        2. Coding accuracy assessment
        3. Underpayment risk score (0-1)
        4. Recommended actions
        
        Return your analysis in JSON format with keys: denial_reasons, coding_assessment, underpayment_risk, recommended_actions
        '''
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a healthcare billing expert AI assistant. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            log.info(f"LLM analysis completed for claim")
            return result
            
        except Exception as e:
            log.error(f"LLM analysis failed: {str(e)}")
            return {
                "error": str(e),
                "denial_reasons": [],
                "coding_assessment": "Analysis failed",
                "underpayment_risk": 0,
                "recommended_actions": []
            }
    
    def classify_denial(self, denial_text: str, historical_denials: List[Dict]) -> Dict[str, Any]:
        context = "\\n".join([
            f"- {d.get('reason', '')}: {d.get('resolution', '')}"
            for d in historical_denials[:5]
        ])
        
        prompt = f'''
        Based on the following denial description, classify the denial type and suggest resolution:
        
        Denial Description: {denial_text}
        
        Historical Similar Denials:
        {context}
        
        Provide:
        1. Denial category
        2. Root cause
        3. Resolution strategy
        4. Prevention recommendations
        
        Return as JSON with keys: category, root_cause, resolution_strategy, prevention_recommendations
        '''
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a healthcare billing denial management expert. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            log.error(f"Denial classification failed: {str(e)}")
            return {"error": str(e), "category": "Unknown", "root_cause": "Analysis failed", "resolution_strategy": "Manual review required", "prevention_recommendations": []}
    
    def detect_underpayment(self, claim_data: Dict[str, Any], payment_data: Dict[str, Any]) -> Dict[str, Any]:
        prompt = f'''
        Analyze if this claim was underpaid:
        
        Claim Information:
        - Procedure Codes: {claim_data.get('procedure_codes', [])}
        - Billed Amount: 
        
        Payment Information:
        - Paid Amount: 
        - Adjustment Codes: {payment_data.get('adjustment_codes', [])}
        
        Determine:
        1. Is this an underpayment? (yes/no)
        2. Confidence score (0-1)
        3. Expected payment amount
        4. Discrepancy reasoning
        5. Action recommended
        
        Return as JSON with keys: is_underpayment, confidence_score, expected_amount, discrepancy_reasoning, action_recommended
        '''
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a healthcare reimbursement analysis expert. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            log.error(f"Underpayment detection failed: {str(e)}")
            return {"error": str(e), "is_underpayment": "unknown", "confidence_score": 0, "expected_amount": 0, "discrepancy_reasoning": "Analysis failed", "action_recommended": "Manual review"}
