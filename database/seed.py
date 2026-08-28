from database.models import db, Employee, Device, KnowledgeArticle, Ticket, TicketHistory, Escalation
from app import create_app
from datetime import datetime

def init_db(app):
    with app.app_context():
        db.create_all()
        # Seed if empty
        if not Employee.query.first():
            print("Auto-initializing database with seed data...")
            seed_data()

def seed_data():
    print("Seeding Employees and Admin...")
    admin = Employee(employee_id='ADMIN01', name='Administrator (IT Lead)', email='admin@company.com', department='IT Operations & Infrastructure', role='System Administrator', is_admin=True)
    admin.set_password('admin123')
    emp1 = Employee(employee_id='EMP001', name='John Doe', email='john.doe@company.com', department='Sales', role='Account Executive', is_admin=False)
    emp1.set_password('password123')
    emp2 = Employee(employee_id='EMP002', name='Jane Smith', email='jane.smith@company.com', department='Finance', role='Analyst', is_admin=False)
    emp2.set_password('password123')
    emp3 = Employee(employee_id='EMP003', name='Mike Johnson', email='mike.johnson@company.com', department='Engineering', role='Software Engineer', is_admin=False)
    emp3.set_password('password123')
    db.session.add_all([admin, emp1, emp2, emp3])
    db.session.commit()

    print("Seeding Devices...")
    dev1 = Device(employee_id=emp1.id, device_id='DEV-S-01', device_type='Laptop', operating_system='Windows 11', hostname='LT-SALES-01', status='Active')
    dev2 = Device(employee_id=emp2.id, device_id='DEV-F-01', device_type='Laptop', operating_system='macOS Sonoma', hostname='LT-FIN-01', status='Active')
    dev3 = Device(employee_id=emp3.id, device_id='DEV-E-01', device_type='Desktop', operating_system='Ubuntu 22.04', hostname='WS-ENG-01', status='Active')
    db.session.add_all([dev1, dev2, dev3])
    db.session.commit()

    print("Seeding Knowledge Base Articles in DB (will also be added to RAG later)...")
    articles = [
        KnowledgeArticle(title="VPN Connection Issues", category="VPN", source="IT Docs",
            content="""If VPN is not connecting:
1. Ensure you have an active internet connection.
2. Check if your credentials are correct and not expired.
3. Completely exit the GlobalProtect or Cisco AnyConnect client.
4. Restart the VPN client and try reconnecting.
5. If it fails, restart your computer.
6. Verify if your account is locked out by trying to access webmail.
If all fails, contact IT support."""),
        KnowledgeArticle(title="Wi-Fi connected but no internet", category="Network", source="Network Team",
            content="""If Wi-Fi is connected but there's no internet:
1. Disconnect and reconnect to the 'Company_Secure' network.
2. Open command prompt/terminal and ping 8.8.8.8. If it replies, it's a DNS issue.
3. Try 'ipconfig /flushdns' on Windows or 'sudo killall -HUP mDNSResponder' on Mac.
4. Check if you are behind the corporate proxy or need to authenticate on the captive portal.
5. Restart your computer.
"""),
        KnowledgeArticle(title="Forgot Password / Password Reset", category="Password", source="Security Policy",
            content="""To reset your password:
1. Go to passwordreset.company.com on a mobile device or another PC.
2. Enter your employee ID and answer your security questions or use the Authenticator app.
3. Create a new password adhering to the 14-character minimum policy.
4. Update the password on your mobile email client and Wi-Fi settings."""),
        KnowledgeArticle(title="Printer is not printing", category="Printer", source="Hardware Ops",
            content="""If the printer is not printing:
1. Ensure the printer is turned on and has paper/toner.
2. Check if the printer displays any error codes on its screen.
3. Remove and re-add the network printer via 'Printers & Scanners'.
4. Clear the print spooler (Windows: net stop spooler -> delete files in PRINTERS folder -> net start spooler).
5. Ensure you are on the corporate network (VPN or office Wi-Fi)."""),
        KnowledgeArticle(title="Outlook not sending emails", category="Email", source="IT Docs",
            content="""If Outlook is not sending emails:
1. Check the bottom right corner of Outlook. It should say 'Connected to Microsoft Exchange'.
2. If it says 'Working Offline', click the Send/Receive tab and toggle 'Work Offline'.
3. Check your Outbox. If an email has a massive attachment, delete it.
4. Restart Outlook.
5. If the issue persists, use Outlook on the Web (OWA) as a temporary workaround.""")
    ]
    db.session.add_all(articles)
    db.session.commit()

    print("Seeding Initial Demo Tickets & Escalations...")
    # 1. Resolved Ticket
    t1 = Ticket(
        ticket_number="INC-2026-0001",
        employee_id=emp1.id,
        title="VPN Connection Failure on Windows 11",
        description="GlobalProtect client is unable to establish connection while working remotely.",
        category="VPN",
        priority="Medium",
        status="Resolved",
        assigned_agent="Network Agent",
        confidence=0.92,
        resolution="### Issue Analysis Complete\nI have analyzed your issue and found a potential solution.\n\n**Recommended Steps:**\n1. Check active internet connectivity\n2. Verify corporate credentials\n3. Restart GlobalProtect client service\n4. Flush DNS cache via ipconfig /flushdns\n\n**Sources Checked:**\n- VPN Connection Issues\n\nIf these steps do not resolve your issue, please reply to this ticket.",
        created_at=datetime.utcnow()
    )
    db.session.add(t1)
    db.session.commit()

    th1 = TicketHistory(ticket_id=t1.id, agent_name="Manager Agent", action="Classified ticket as 'VPN' with Medium priority.")
    th2 = TicketHistory(ticket_id=t1.id, agent_name="Knowledge Agent", action="Retrieved 'VPN Connection Issues' article.")
    th3 = TicketHistory(ticket_id=t1.id, agent_name="Evaluation Agent", action="Evaluated resolution probability at 92.0%. Result: Resolved.")
    th4 = TicketHistory(ticket_id=t1.id, agent_name="Response Agent", action="Generated user resolution guide.")
    db.session.add_all([th1, th2, th3, th4])

    # 2. Escalated Ticket
    t2 = Ticket(
        ticket_number="INC-2026-0002",
        employee_id=emp2.id,
        title="MacBook completely dead and will not turn on",
        description="MacBook Pro screen went black during finance review and smells like burnt plastic. Power adapter light does not illuminate.",
        category="Hardware",
        priority="Critical",
        status="Escalated",
        assigned_agent="Hardware Support Team",
        confidence=0.35,
        escalation_reason="Physical hardware damage detected. On-site IT hardware technician required.",
        resolution="### Human Support Required\nI was unable to fully resolve this issue automatically (Confidence: 35.0%).\n**Reason for escalation:** Physical hardware damage detected.\n\nYour ticket has been escalated to the Hardware Support Team. An IT technician will contact you shortly to arrange hardware inspection.",
        created_at=datetime.utcnow()
    )
    db.session.add(t2)
    db.session.commit()

    th5 = TicketHistory(ticket_id=t2.id, agent_name="Manager Agent", action="Classified ticket as 'Hardware' with Critical priority.")
    th6 = TicketHistory(ticket_id=t2.id, agent_name="Evaluation Agent", action="Evaluated resolution probability at 35.0%. Result: Escalated due to critical hardware failure.")
    th7 = TicketHistory(ticket_id=t2.id, agent_name="Response Agent", action="Generated escalation notification to Hardware Ops.")
    db.session.add_all([th5, th6, th7])

    # Escalation record for t2
    esc = Escalation(
        ticket_id=t2.id,
        reason="Physical hardware failure (laptop motherboard power failure)",
        priority="Critical",
        assigned_team="Hardware Support Team",
        status="Pending",
        created_at=datetime.utcnow()
    )
    db.session.add(esc)
    db.session.commit()

    print("Database seeded successfully with users, knowledge articles, and demo tickets.")

def seed_database():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_data()

if __name__ == '__main__':
    seed_database()
