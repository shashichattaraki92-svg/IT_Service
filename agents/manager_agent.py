from config import Config
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate

def get_llm():
    if Config.DEMO_MODE:
        return None # Demo mode doesn't use the LLM
    return Ollama(model=Config.OLLAMA_MODEL, base_url=Config.OLLAMA_BASE_URL)

def manager_node(state):
    print(f"--- MANAGER AGENT for Ticket {state.get('ticket_id')} ---")
    issue = state['issue_title'] + ": " + state['issue_description']
    
    if Config.DEMO_MODE:
        # Deterministic logic for Demo Mode
        issue_lower = issue.lower()
        if "vpn" in issue_lower:
            category = "VPN"
            priority = "High"
        elif "wi-fi" in issue_lower or "network" in issue_lower:
            category = "Network"
            priority = "Critical" if "entire" in issue_lower else "Medium"
        elif "password" in issue_lower:
            category = "Password"
            priority = "Low"
        elif "email" in issue_lower or "outlook" in issue_lower:
            category = "Email"
            priority = "Medium"
        elif "printer" in issue_lower:
            category = "Printer"
            priority = "Low"
        elif "software" in issue_lower:
            category = "Software"
            priority = "Low"
        elif "turn" in issue_lower or "laptop" in issue_lower:
            category = "Hardware"
            priority = "High"
        else:
            category = "Other"
            priority = "Medium"
            
        state['category'] = category
        state['priority'] = priority
        state['needs_troubleshooting'] = True
    else:
        # Actual LLM call
        llm = get_llm()
        prompt = f"""
You are the Manager Agent for an IT Service Desk. 
Analyze the following issue:
"{issue}"

Classify it into one of these categories: VPN, Wi-Fi, Network, Email, Password, Login, Account, Hardware, Software, Printer, Security, Other.
Assign a priority: Low, Medium, High, Critical.

Output only in this format:
Category: <category>
Priority: <priority>
"""
        response = llm.invoke(prompt)
        # Parse response
        cat_line = [line for line in response.split('\\n') if 'Category:' in line]
        pri_line = [line for line in response.split('\\n') if 'Priority:' in line]
        
        state['category'] = cat_line[0].split(':')[1].strip() if cat_line else "Other"
        state['priority'] = pri_line[0].split(':')[1].strip() if pri_line else "Medium"
        state['needs_troubleshooting'] = True

    # Log activity
    state['activity_log'] = state.get('activity_log', [])
    state['activity_log'].append({
        "agent": "Manager Agent",
        "action": f"Classified issue as {state['category']} with {state['priority']} priority."
    })
    
    return state
