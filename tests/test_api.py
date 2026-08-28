import pytest
from app import create_app
from database.models import db, Employee, Ticket

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    
    with app.app_context():
        db.drop_all()
        db.create_all()
        # Create a test employee
        emp = Employee(employee_id='TEST01', name='Test User', email='test@test.com')
        db.session.add(emp)
        db.session.commit()
        
    yield app
    
    with app.app_context():
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_get_dashboard_stats(client):
    response = client.get('/api/dashboard/stats')
    assert response.status_code == 200
    data = response.get_json()
    assert "total" in data

def test_create_ticket(client):
    response = client.post('/api/tickets', json={
        "employee_id": "TEST01",
        "title": "VPN Issue",
        "description": "VPN is down"
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "VPN Issue"
    assert data["status"] == "Open"

def test_create_ticket_invalid_user(client):
    response = client.post('/api/tickets', json={
        "employee_id": "INVALID",
        "title": "VPN Issue",
        "description": "VPN is down"
    })
    assert response.status_code == 404
