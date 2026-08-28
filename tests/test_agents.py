import pytest
from app import create_app
from agents.manager_agent import manager_node
from agents.evaluation_agent import evaluation_node

@pytest.fixture
def app_context():
    app = create_app()
    app.config["DEMO_MODE"] = True
    with app.app_context():
        yield app

def test_manager_agent_demo(app_context):
    state = {
        "issue_title": "VPN is down",
        "issue_description": "Can't connect to VPN",
        "ticket_id": 1,
        "activity_log": []
    }
    new_state = manager_node(state)
    assert new_state["category"] == "VPN"
    assert new_state["priority"] == "High"
    assert new_state["needs_troubleshooting"] is True

def test_evaluation_agent_demo(app_context):
    state = {
        "issue_title": "Printer issue",
        "issue_description": "Printer is not printing",
        "category": "Printer",
        "priority": "Low",
        "troubleshooting_steps": ["Step 1", "Step 2"],
        "ticket_id": 1,
        "activity_log": []
    }
    
    new_state = evaluation_node(state)
    assert new_state["is_resolved"] is True
    
def test_evaluation_agent_critical(app_context):
    state = {
        "issue_title": "Laptop dead",
        "issue_description": "Laptop won't turn on",
        "category": "Hardware",
        "priority": "Critical",
        "troubleshooting_steps": ["Step 1"],
        "ticket_id": 1,
        "activity_log": []
    }
    
    new_state = evaluation_node(state)
    assert new_state["is_resolved"] is False
    assert "Critical" in new_state["escalation_reason"] or "critical" in new_state["escalation_reason"].lower() or "intervention" in new_state["escalation_reason"].lower()
