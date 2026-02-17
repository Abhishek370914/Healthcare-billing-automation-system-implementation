import pytest
from datetime import datetime
from src.agents.billing_automation_agent import BillingAutomationAgent
from src.rules_engine.billing_rules import BillingRulesEngine

@pytest.fixture
def agent():
    return BillingAutomationAgent()

@pytest.fixture
def rules_engine():
    return BillingRulesEngine()

def test_timely_filing_valid(rules_engine):
    service_date = datetime(2024, 1, 1)
    submission_date = datetime(2024, 2, 1)
    
    result = rules_engine.validate_timely_filing(service_date, submission_date)
    
    assert result['is_valid'] == True
    assert result['days_elapsed'] == 31

def test_timely_filing_invalid(rules_engine):
    service_date = datetime(2024, 1, 1)
    submission_date = datetime(2024, 5, 1)
    
    result = rules_engine.validate_timely_filing(service_date, submission_date)
    
    assert result['is_valid'] == False
    assert result['days_elapsed'] > 90

def test_underpayment_detection(rules_engine):
    expected = 5000.00
    paid = 3500.00
    
    result = rules_engine.check_underpayment(expected, paid)
    
    assert result['is_underpayment'] == True
    assert result['variance_percentage'] == 0.3

def test_high_value_claim(rules_engine):
    amount = 15000.00
    
    result = rules_engine.flag_high_value_claim(amount)
    
    assert result['is_flagged'] == True