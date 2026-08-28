from database.models import db, Ticket, TicketHistory, Employee, Escalation
from workflow.graph import graph_app
import random
import string

def generate_ticket_number():
    """Generates a unique ticket number like TKT-123456"""
    chars = string.ascii_uppercase + string.digits
    while True:
        ticket_num = 'TKT-' + ''.join(random.choices(chars, k=6))
        if not Ticket.query.filter_by(ticket_number=ticket_num).first():
            return ticket_num

def process_ticket_workflow(ticket_id):
    """Runs the LangGraph workflow for a given ticket."""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return None
        
    employee = Employee.query.get(ticket.employee_id)
    
    # Initialize state
    initial_state = {
        "ticket_id": ticket.id,
        "employee_id": employee.employee_id,
        "issue_title": ticket.title,
        "issue_description": ticket.description,
        "activity_log": []
    }
    
    # Run the graph
    print(f"Starting workflow for ticket {ticket_id}")
    final_state = graph_app.invoke(initial_state)
    
    # Update ticket based on final state
    ticket.category = final_state.get('category', 'Unknown')
    ticket.priority = final_state.get('priority', 'Medium')
    ticket.confidence = final_state.get('confidence_score', 0.0)
    
    is_resolved = final_state.get('is_resolved', False)
    ticket.status = 'Resolved' if is_resolved else 'Escalated'
    
    ticket.resolution = final_state.get('final_response', '')
    
    if not is_resolved:
        ticket.escalation_reason = final_state.get('escalation_reason', 'AI unable to resolve')
        # Create escalation record
        escalation = Escalation(
            ticket_id=ticket.id,
            reason=ticket.escalation_reason,
            priority=ticket.priority,
            assigned_team='Tier 2 Support'
        )
        db.session.add(escalation)
        
    # Add history logs
    for log in final_state.get('activity_log', []):
        history = TicketHistory(
            ticket_id=ticket.id,
            agent_name=log['agent'],
            action=log['action']
        )
        db.session.add(history)
        
    db.session.commit()
    
    return ticket.to_dict()
