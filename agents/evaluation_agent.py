from config import Config
from agents.manager_agent import get_llm

def evaluation_node(state):
    print(f"--- EVALUATION AGENT for Ticket {state.get('ticket_id')} ---")
    
    issue = state['issue_title'] + ": " + state['issue_description']
    category = state.get('category', '')
    priority = state.get('priority', '')
    steps = state.get('troubleshooting_steps', [])
    knowledge = state.get('knowledge_articles', [])
    
    if Config.DEMO_MODE:
        # Simple heuristics for demo
        is_resolved = True
        confidence = 0.90
        reason = ""
        
        if priority == "Critical" or "hardware" in category.lower() or "turn on" in issue.lower():
            is_resolved = False
            confidence = 0.40
            reason = "Issue requires physical intervention or is critical priority."
        elif not steps:
            is_resolved = False
            confidence = 0.30
            reason = "No troubleshooting steps could be generated."
            
        state['is_resolved'] = is_resolved
        state['confidence_score'] = confidence
        state['escalation_reason'] = reason
    else:
        llm = get_llm()
        prompt = f"""
You are an Evaluation Agent. Your job is to determine if the generated troubleshooting steps are likely to resolve the user's issue, or if human escalation is required.

Issue: {issue}
Priority: {priority}
Generated Steps: {steps}

Answer only in this format:
Resolved: <Yes/No>
Confidence: <0.0 to 1.0>
Reason: <Brief reason>
"""
        response = llm.invoke(prompt)
        
        res_line = [line for line in response.split('\\n') if 'Resolved:' in line]
        conf_line = [line for line in response.split('\\n') if 'Confidence:' in line]
        reason_line = [line for line in response.split('\\n') if 'Reason:' in line]
        
        resolved_str = res_line[0].split(':')[1].strip().lower() if res_line else "no"
        state['is_resolved'] = "yes" in resolved_str
        
        try:
            state['confidence_score'] = float(conf_line[0].split(':')[1].strip()) if conf_line else 0.5
        except:
            state['confidence_score'] = 0.5
            
        state['escalation_reason'] = reason_line[0].split(':')[1].strip() if reason_line else "AI could not determine resolution."

    # Force escalation if confidence is too low or priority is critical
    if state['confidence_score'] < 0.7 or state['priority'] == 'Critical':
        state['is_resolved'] = False
        if not state.get('escalation_reason'):
            state['escalation_reason'] = "Low confidence or critical priority."

    log_msg = f"Evaluated resolution probability at {state['confidence_score']*100}%. Result: {'Resolved' if state['is_resolved'] else 'Escalated'}."
    state['activity_log'].append({
        "agent": "Evaluation Agent",
        "action": log_msg
    })
    
    return state
