import os
from flask import Flask
from config import Config
from database.models import db, Employee, Device, KnowledgeArticle, Ticket, TicketHistory, Escalation
from flask_login import LoginManager

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'views.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return Employee.query.get(int(user_id))

    with app.app_context():
        # Auto-init and seed DB if tables are missing
        from database.seed import init_db
        init_db(app)

        # Import routes
        from routes import api, views
        app.register_blueprint(api.api_bp, url_prefix='/api')
        app.register_blueprint(views.views_bp)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
