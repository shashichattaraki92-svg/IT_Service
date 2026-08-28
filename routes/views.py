from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from database.models import Employee

views_bp = Blueprint('views', __name__)

@views_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('views.index'))
        
    is_admin_mode = request.args.get('role') == 'admin' or request.path.startswith('/admin')
    
    if request.method == 'POST':
        employee_id = request.form.get('employee_id', '').strip()
        password = request.form.get('password', '')
        
        user = Employee.query.filter_by(employee_id=employee_id).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('views.index'))
        else:
            flash('Invalid ID or password. Please try again.')
            
    return render_template('login.html', is_admin_mode=is_admin_mode)

@views_bp.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    return login()

@views_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('views.login'))

@views_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@views_bp.route('/')
@login_required
def index():
    return render_template('dashboard.html')

@views_bp.route('/create-ticket')
@login_required
def create_ticket():
    return render_template('create_ticket.html')

@views_bp.route('/tickets')
@login_required
def tickets():
    return render_template('tickets.html')

@views_bp.route('/ticket/<int:ticket_id>')
@login_required
def ticket_details(ticket_id):
    return render_template('ticket_details.html', ticket_id=ticket_id)

@views_bp.route('/escalations')
@login_required
def escalations():
    return render_template('escalations.html')
