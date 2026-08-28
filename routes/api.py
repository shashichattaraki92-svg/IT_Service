from flask import Blueprint, jsonify, request
from database.models import db, Ticket, Employee, TicketHistory, KnowledgeArticle, Escalation
from services.ticket_service import generate_ticket_number, process_ticket_workflow

api_bp = Blueprint('api', __name__)

@api_bp.route('/tickets', methods=['GET'])
def get_tickets():
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tickets])

@api_bp.route('/tickets', methods=['POST'])
def create_ticket():
    data = request.json
    emp_id = data.get('employee_id')
    title = data.get('title')
    description = data.get('description')
    
    if not all([emp_id, title, description]):
        return jsonify({"error": "Missing required fields"}), 400
        
    employee = Employee.query.filter_by(employee_id=emp_id).first()
    if not employee:
        return jsonify({"error": "Employee not found"}), 404
        
    ticket = Ticket(
        ticket_number=generate_ticket_number(),
        employee_id=employee.id,
        title=title,
        description=description,
        status='Open'
    )
    
    db.session.add(ticket)
    db.session.commit()
    
    return jsonify(ticket.to_dict()), 201

@api_bp.route('/tickets/<int:id>', methods=['GET'])
def get_ticket(id):
    ticket = Ticket.query.get_or_404(id)
    return jsonify(ticket.to_dict())

@api_bp.route('/tickets/<int:id>/process', methods=['POST'])
def process_ticket(id):
    ticket = Ticket.query.get_or_404(id)
    if ticket.status not in ['Open', 'In Progress']:
        return jsonify({"error": "Ticket is already processed"}), 400
        
    ticket.status = 'In Progress'
    db.session.commit()
    
    # Process through LangGraph
    result = process_ticket_workflow(id)
    
    return jsonify(result)

@api_bp.route('/tickets/<int:id>/activity', methods=['GET'])
def get_ticket_activity(id):
    history = TicketHistory.query.filter_by(ticket_id=id).order_by(TicketHistory.timestamp.asc()).all()
    return jsonify([h.to_dict() for h in history])

@api_bp.route('/employees/<string:employee_id>', methods=['GET'])
def get_employee(employee_id):
    employee = Employee.query.filter_by(employee_id=employee_id).first()
    if not employee:
        return jsonify({"error": "Employee not found"}), 404
    return jsonify(employee.to_dict())

@api_bp.route('/knowledge', methods=['GET'])
def get_knowledge():
    articles = KnowledgeArticle.query.all()
    return jsonify([{
        'id': a.id,
        'title': a.title,
        'category': a.category,
        'source': a.source
    } for a in articles])

@api_bp.route('/escalations', methods=['GET'])
def get_escalations():
    escalations = Escalation.query.all()
    return jsonify([e.to_dict() for e in escalations])

@api_bp.route('/dashboard/stats', methods=['GET'])
def dashboard_stats():
    total_tickets = Ticket.query.count()
    open_tickets = Ticket.query.filter_by(status='Open').count()
    in_progress = Ticket.query.filter_by(status='In Progress').count()
    resolved = Ticket.query.filter_by(status='Resolved').count()
    escalated = Ticket.query.filter_by(status='Escalated').count()
    
    # Category counts for charts
    from sqlalchemy import func
    categories = db.session.query(Ticket.category, func.count(Ticket.id)).group_by(Ticket.category).all()
    category_data = {c[0]: c[1] for c in categories if c[0]}
    
    # Status counts
    status_counts = db.session.query(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status).all()
    status_data = {c[0]: c[1] for c in status_counts}
    
    return jsonify({
        "total": total_tickets,
        "open": open_tickets,
        "in_progress": in_progress,
        "resolved": resolved,
        "escalated": escalated,
        "categories": category_data,
        "statuses": status_data
    })
