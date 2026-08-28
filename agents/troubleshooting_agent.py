from config import Config
from agents.manager_agent import get_llm

def troubleshooting_node(state):
    print(f"--- TROUBLESHOOTING AGENT for Ticket {state.get('ticket_id')} ---")
    
    issue = state['issue_title'] + ": " + state['issue_description']
    articles = state.get('knowledge_articles', [])
    context = "\\n\\n".join([f"Source: {a['title']}\\n{a['content']}" for a in articles])
    
    if Config.DEMO_MODE:
        steps = []
        if "vpn" in issue.lower():
            steps = ["Check internet connection", "Verify credentials", "Restart VPN client", "Restart computer"]
        elif "wi-fi" in issue.lower() or "network" in issue.lower():
            steps = ["Reconnect to network", "Flush DNS", "Check proxy settings"]
        elif "password" in issue.lower():
            steps = ["Go to passwordreset.company.com", "Use Authenticator app to verify", "Create new 14-char password"]
        elif "printer" in issue.lower():
            steps = ["Check power and paper", "Re-add network printer", "Clear print spooler"]
        elif "email" in issue.lower():
            steps = ["Check connection status in Outlook", "Toggle Work Offline", "Restart Outlook"]
        else:
            steps = ["Restart the application", "Reboot your computer", "Contact IT support"]
            
        state['troubleshooting_steps'] = steps
    else:
        llm = get_llm()
        prompt = f"""
You are an IT Troubleshooting Agent.
Issue: {issue}
Category: {state['category']}
Device Info: {state.get('device_info', {}).get('operating_system', 'Unknown')}

Available Knowledge Base Context:
{context}

Provide safe, step-by-step troubleshooting instructions to resolve the issue. Do NOT include any dangerous commands.
List the steps clearly.
"""
        response = llm.invoke(prompt)
        # Parse into a list of steps
        steps = [line.strip('- ').strip() for line in response.split('\\n') if line.strip() and not line.lower().startswith('here')]
        state['troubleshooting_steps'] = steps
        
    state['activity_log'].append({
        "agent": "Troubleshooting Agent",
        "action": f"Generated {len(state['troubleshooting_steps'])} troubleshooting steps."
    })
    
    return state
