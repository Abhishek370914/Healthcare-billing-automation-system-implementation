import PyPDF2
import pdfplumber
from typing import Dict, Any, List
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.utils.logger import log

class DocumentParser:
    def __init__(self):
        self.supported_formats = ['.pdf', '.txt', '.docx']
    
    def parse_document(self, file_path: str) -> Dict[str, Any]:
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = path.suffix.lower()
        
        if extension == '.pdf':
            return self.parse_pdf(file_path)
        elif extension == '.txt':
            return self.parse_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")
    
    def parse_pdf(self, file_path: str) -> Dict[str, Any]:
        log.info(f"Parsing PDF: {file_path}")
        
        result = {
            'text': '',
            'tables': [],
            'metadata': {},
            'structured_data': {}
        }
        
        try:
            with pdfplumber.open(file_path) as pdf:
                full_text = []
                
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        full_text.append(text)
                    
                    tables = page.extract_tables()
                    if tables:
                        result['tables'].extend([
                            {'page': page_num, 'data': table}
                            for table in tables
                        ])
                
                result['text'] = '\\n'.join(full_text)
                result['metadata']['total_pages'] = len(pdf.pages)
            
            result['structured_data'] = self._extract_structured_data(result['text'])
            
            log.info(f"Successfully parsed PDF: {len(result['text'])} characters")
            return result
            
        except Exception as e:
            log.error(f"Error parsing PDF {file_path}: {str(e)}")
            raise
    
    def parse_text(self, file_path: str) -> Dict[str, Any]:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        return {
            'text': text,
            'tables': [],
            'metadata': {},
            'structured_data': self._extract_structured_data(text)
        }
    
    def _extract_structured_data(self, text: str) -> Dict[str, Any]:
        data = {}
        
        claim_pattern = r'Claim\\s*(?:Number|#|ID)[:\\s]*([A-Z0-9-]+)'
        claim_match = re.search(claim_pattern, text, re.IGNORECASE)
        if claim_match:
            data['claim_number'] = claim_match.group(1)
        
        patient_pattern = r'Patient\\s*(?:Name)?[:\\s]*([A-Z][a-z]+\\s+[A-Z][a-z]+)'
        patient_match = re.search(patient_pattern, text, re.IGNORECASE)
        if patient_match:
            data['patient_name'] = patient_match.group(1)
        
        amount_patterns = {
            'billed_amount': r'(?:Billed|Charged)\\s*Amount[:\\s]*\\True([\\d,]+\\.?\\d*)',
            'paid_amount': r'(?:Paid|Payment)\\s*Amount[:\\s]*\\True([\\d,]+\\.?\\d*)',
            'patient_responsibility': r'Patient\\s*Responsibility[:\\s]*\\True([\\d,]+\\.?\\d*)'
        }
        
        for key, pattern in amount_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data[key] = float(match.group(1).replace(',', ''))
        
        date_pattern = r'Service\\s*Date[:\\s]*(\\d{1,2}[/-]\\d{1,2}[/-]\\d{2,4})'
        date_match = re.search(date_pattern, text, re.IGNORECASE)
        if date_match:
            data['service_date'] = date_match.group(1)
        
        denial_pattern = r'(?:Denial|Rejection)\\s*(?:Code|Reason)[:\\s]*([A-Z0-9-]+)'
        denial_match = re.search(denial_pattern, text, re.IGNORECASE)
        if denial_match:
            data['denial_code'] = denial_match.group(1)
        
        return data

class EOBParser(DocumentParser):
    def parse_eob(self, file_path: str) -> Dict[str, Any]:
        base_result = self.parse_document(file_path)
        eob_data = self._extract_eob_specific_data(base_result['text'])
        base_result['eob_data'] = eob_data
        return base_result
    
    def _extract_eob_specific_data(self, text: str) -> Dict[str, Any]:
        data = {}
        
        insurance_pattern = r'(?:Insurance|Payer)[:\\s]*([A-Za-z\\s&]+(?:Inc|LLC|Corp)?)'
        match = re.search(insurance_pattern, text, re.IGNORECASE)
        if match:
            data['insurance_company'] = match.group(1).strip()
        
        policy_pattern = r'(?:Policy|Group)\\s*(?:Number|#)[:\\s]*([A-Z0-9-]+)'
        match = re.search(policy_pattern, text, re.IGNORECASE)
        if match:
            data['policy_number'] = match.group(1)
        
        adjustment_pattern = r'Adjustment\\s*Code[:\\s]*([A-Z0-9]+)'
        adjustments = re.findall(adjustment_pattern, text, re.IGNORECASE)
        if adjustments:
            data['adjustment_codes'] = adjustments
        
        return data
