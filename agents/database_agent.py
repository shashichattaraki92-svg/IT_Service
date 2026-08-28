from database.models import Employee, Device

def database_node(state):
    print(f"--- DATABASE AGENT for Ticket {state.get('ticket_id')} ---")
    emp_id = state['employee_id']
    
    # We must use app context if calling from thread. 
    # Assumes caller manages context, or we can do it explicitly.
    # For now, assume context is active.
    
    employee = Employee.query.filter_by(employee_id=emp_id).first()
    if employee:
        state['employee_info'] = employee.to_dict()
        device = Device.query.filter_by(employee_id=employee.id).first()
        if device:
            state['device_info'] = device.to_dict()
        else:
            state['device_info'] = {"error": "No device found"}
    else:
        state['employee_info'] = {"error": "Employee not found"}
        state['device_info'] = {"error": "N/A"}
        
    state['activity_log'].append({
        "agent": "Database Agent",
        "action": f"Retrieved data for employee {emp_id}."
    })
    
    return state
