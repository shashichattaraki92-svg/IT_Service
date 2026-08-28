from rag.knowledge_base import retrieve_knowledge

def knowledge_node(state):
    print(f"--- KNOWLEDGE AGENT for Ticket {state.get('ticket_id')} ---")
    query = state['category'] + " " + state['issue_title']
    
    docs = retrieve_knowledge(query, k=2)
    
    articles = []
    for doc in docs:
        articles.append({
            "title": doc.metadata.get("title", "Unknown"),
            "content": doc.page_content,
            "source": doc.metadata.get("source", "Unknown")
        })
        
    state['knowledge_articles'] = articles
    
    titles = [a['title'] for a in articles]
    log_msg = f"Retrieved articles: {', '.join(titles)}" if titles else "No relevant knowledge found."
    
    state['activity_log'].append({
        "agent": "Knowledge Agent",
        "action": log_msg
    })
    
    return state
