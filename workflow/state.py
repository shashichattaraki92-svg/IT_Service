from typing import TypedDict, List, Dict, Any, Optional

class TicketState(TypedDict):
    ticket_id: int
    employee_id: str
    issue_title: str
    issue_description: str
    
    # Manager outputs
    category: str
    priority: str
    needs_troubleshooting: bool
    
    # Database outputs
    employee_info: Dict[str, Any]
    device_info: Dict[str, Any]
    
    # Knowledge outputs
    knowledge_articles: List[Dict[str, str]]
    
    # Troubleshooting outputs
    troubleshooting_steps: List[str]
    
    # Evaluation outputs
    is_resolved: bool
    confidence_score: float
    escalation_reason: str
    
    # Final Response
    final_response: str
    
    # Execution history
    activity_log: List[Dict[str, str]]
