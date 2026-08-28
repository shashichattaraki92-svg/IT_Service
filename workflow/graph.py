from langgraph.graph import StateGraph, END
from workflow.state import TicketState
from agents.manager_agent import manager_node
from agents.database_agent import database_node
from agents.knowledge_agent import knowledge_node
from agents.troubleshooting_agent import troubleshooting_node
from agents.evaluation_agent import evaluation_node
from agents.response_agent import response_node

def should_troubleshoot(state: TicketState):
    """Conditional router based on manager classification."""
    if state.get("needs_troubleshooting", True):
        return "troubleshoot"
    return "evaluate"

def build_graph():
    # Initialize the graph
    workflow = StateGraph(TicketState)
    
    # Add nodes
    workflow.add_node("manager", manager_node)
    workflow.add_node("database", database_node)
    workflow.add_node("knowledge", knowledge_node)
    workflow.add_node("troubleshooter", troubleshooting_node)
    workflow.add_node("evaluator", evaluation_node)
    workflow.add_node("responder", response_node)
    
    # Define edges
    # Standard flow starts at manager
    workflow.set_entry_point("manager")
    
    # Manager goes to Database
    workflow.add_edge("manager", "database")
    
    # Database goes to Knowledge
    workflow.add_edge("database", "knowledge")
    
    # Knowledge goes to Troubleshooter
    workflow.add_edge("knowledge", "troubleshooter")
    
    # Troubleshooter goes to Evaluator
    workflow.add_edge("troubleshooter", "evaluator")
    
    # Evaluator goes to Responder
    workflow.add_edge("evaluator", "responder")
    
    # Responder ends the workflow
    workflow.add_edge("responder", END)
    
    # Compile graph
    app = workflow.compile()
    
    return app

# Singleton instance
graph_app = build_graph()
