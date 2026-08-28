def response_node(state):
    print(f"--- RESPONSE AGENT for Ticket {state.get('ticket_id')} ---")
    
    is_resolved = state.get('is_resolved', False)
    steps = state.get('troubleshooting_steps', [])
    knowledge = state.get('knowledge_articles', [])
    
    response = []
    
    if is_resolved:
        response.append("### Issue Analysis Complete")
        response.append("I have analyzed your issue and found a potential solution.")
        response.append("\n**Recommended Steps:**")
        
        if steps:
            for i, step in enumerate(steps, 1):
                response.append(f"{i}. {step}")
        else:
            response.append("Please restart your device and try again.")
            
        if knowledge:
            response.append("\n**Sources Checked:**")
            for k in knowledge:
                response.append(f"- {k['title']}")
                
        response.append("\nIf these steps do not resolve your issue, please reply to this ticket or contact IT Support directly.")
    else:
        response.append("### Human Support Required")
        response.append(f"I was unable to fully resolve this issue automatically (Confidence: {state.get('confidence_score', 0)*100}%).")
        response.append(f"**Reason for escalation:** {state.get('escalation_reason', 'Requires human intervention.')}")
        
        if steps:
            response.append("\nWhile you wait for an agent, you can try these preliminary steps:")
            for i, step in enumerate(steps[:3], 1): # Show max 3 steps
                response.append(f"{i}. {step}")
                
        response.append("\nYour ticket has been escalated to the IT Support team. They will contact you shortly.")
        
    final_text = "\n".join(response)
    state['final_response'] = final_text
    
    state['activity_log'].append({
        "agent": "Response Agent",
        "action": "Generated final user-facing response."
    })
    
    return state
