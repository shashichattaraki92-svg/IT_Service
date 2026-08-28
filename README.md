# Multi-Agent AI IT Service Desk

A complete, fully functional IT Service Management platform powered by a multi-agent AI architecture.

## Objectives
- Automate IT support ticket handling using specialized AI agents.
- Provide a responsive, modern web interface.
- Integrate RAG (Retrieval-Augmented Generation) for accurate troubleshooting using a knowledge base.
- Utilize local LLMs (Ollama) to ensure privacy and low latency.
- Support a Demo Mode when Ollama is unavailable.

## Features
- **Manager Agent:** Classifies tickets and assigns priorities.
- **Database Agent:** Retrieves user and device context from SQLite.
- **Knowledge Agent:** Searches ChromaDB for relevant articles via HuggingFace Embeddings.
- **Troubleshooting Agent:** Analyzes problems and generates step-by-step solutions.
- **Evaluation Agent:** Determines if the issue is solved or needs escalation.
- **Response Agent:** Compiles the final response.

## Architecture

### System Architecture
```mermaid
graph TD
    UI[Web UI / Flask] --> API[REST API]
    API --> DB[(SQLite Database)]
    API --> Orchestrator[LangGraph Orchestrator]
    Orchestrator --> Agents[Multi-Agent System]
    Agents --> LLM[Local LLM / Ollama]
    Agents --> RAG[(ChromaDB)]
```

### Multi-Agent Workflow
```mermaid
graph TD
    Manager --> Database
    Database --> Knowledge
    Knowledge --> Troubleshooter
    Troubleshooter --> Evaluator
    Evaluator -->|Resolved| Responder
    Evaluator -->|Escalated| Responder
```

## Technologies
- Python, Flask, SQLAlchemy, SQLite
- LangChain, LangGraph, Ollama, ChromaDB, HuggingFace
- Bootstrap 5, Chart.js, HTML/CSS/JS

## Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env as necessary (e.g., set DEMO_MODE=false to use Ollama)
   ```
4. Seed the database and RAG:
   ```bash
   python -m database.seed
   python -m rag.knowledge_base
   ```

## How to Run
```bash
python app.py
```
Access the application at `http://127.0.0.1:5000`

## Demo Instructions
1. Navigate to **Create Request**.
2. Enter `EMP001` as the Employee ID.
3. Test various queries like:
   - "VPN is not connecting"
   - "Wi-Fi is connected but internet is not working"
   - "I forgot my password"
   - "My laptop is not turning on" (will trigger escalation)

## Testing
Run the pytest suite:
```bash
pytest tests/
```

## API Endpoints
- `GET /api/tickets`
- `POST /api/tickets`
- `GET /api/tickets/<id>`
- `POST /api/tickets/<id>/process`
- `GET /api/tickets/<id>/activity`
- `GET /api/dashboard/stats`
- `GET /api/escalations`
- `GET /api/knowledge`
