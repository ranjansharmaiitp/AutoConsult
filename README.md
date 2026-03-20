# 🧠 AutoConsult — Enterprise Multi-Agent AI Consulting System

> **An agentic AI system that takes a business problem, researches it with real web data, applies proven consulting frameworks, estimates ROI, and produces an executive-ready report — all autonomously.**

Built with **LangGraph**, **LangChain**, **Groq (free tier)**, **FastAPI**, and **Streamlit**.

---

## Architecture

```
User Input
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                  LangGraph StateGraph                   │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │
│  │ Research │→ │Framework │→ │   ROI    │→ │ Report │ │
│  │  Agent   │  │  Agent   │  │  Agent   │  │ Agent  │ │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘ │
│       │                                                  │
│  [Web Search]                                           │
└─────────────────────────────────────────────────────────┘
    │
    ▼
FastAPI Backend  →  Streamlit UI
```

### Agents

| Agent | Role | Tools |
|-------|------|-------|
| **Research Agent** | Web research — industry trends, competitors, case studies | DuckDuckGo / Tavily Search |
| **Framework Agent** | SWOT, Porter's Five Forces, Root Cause, Strategic Options | LLM reasoning |
| **ROI Agent** | Financial model — ROI, NPV, payback period, scenarios | LLM reasoning |
| **Report Agent** | Synthesises all outputs into an executive consulting report | LLM reasoning |

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Orchestration | LangGraph 0.2+ |
| LLM Framework | LangChain 0.3+ |
| Language Model | Groq (Llama 3.3 70B) — free tier |
| Web Search | DuckDuckGo (free) / Tavily |
| API Backend | FastAPI + Uvicorn |
| Frontend | Streamlit |
| Containerisation | Docker + Docker Compose |

---

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/your-username/autoconsult.git
cd autoconsult

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get a **free** Groq API key at → https://console.groq.com/keys

### 3. Run the Backend

```bash
uvicorn backend.main:app --reload
# API running at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 4. Run the Frontend

```bash
# In a new terminal:
streamlit run frontend/app.py
# UI at http://localhost:8501
```

### 5. (Optional) Docker

```bash
cp .env.example .env    # fill in your keys
docker-compose up --build
# API: http://localhost:8000
# UI:  http://localhost:8501
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/health` | Health check |
| `POST` | `/api/analyze` | Submit analysis job |
| `GET`  | `/api/status/{job_id}` | Poll job status |
| `GET`  | `/api/report/{job_id}` | Get full results |
| `GET`  | `/api/stream/{job_id}` | SSE live updates |
| `GET`  | `/api/models` | Current model config |

### Example Request

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "problem_statement": "Our e-commerce company has a 35% cart abandonment rate. We need to identify root causes and recover $2M in lost annual revenue.",
    "industry": "Retail & E-Commerce",
    "company_size": "SME (51-500)",
    "challenge_type": "Revenue Growth",
    "budget_range": "$50K - $200K",
    "timeline": "6 months"
  }'
```

---

## Project Structure

```
AutoConsult/
├── backend/
│   ├── main.py                  # FastAPI app — routes, SSE streaming
│   ├── config.py                # Centralised env-based config
│   ├── graph/
│   │   ├── state.py             # LangGraph shared state definition
│   │   └── workflow.py          # StateGraph builder — wires all agents
│   ├── agents/
│   │   ├── _llm_factory.py      # Groq/OpenAI LLM factory
│   │   ├── research_agent.py    # ReAct agent with web search
│   │   ├── framework_agent.py   # Consulting framework analyser
│   │   ├── roi_agent.py         # Financial ROI modeller
│   │   └── report_agent.py      # Executive report synthesiser
│   ├── tools/
│   │   └── search_tools.py      # DuckDuckGo/Tavily tool factory
│   └── models/
│       └── schemas.py           # Pydantic request/response schemas
├── frontend/
│   └── app.py                   # Streamlit UI
├── requirements.txt
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

---

## Supported LLM Providers

| Provider | Models | Cost |
|----------|--------|------|
| **Groq** (default) | `llama-3.3-70b-versatile`, `mixtral-8x7b-32768` | Free tier |
| **OpenAI** | `gpt-4o-mini`, `gpt-4o` | Pay per use |

Switch providers in `.env`:
```env
LLM_PROVIDER=groq   # or openai
```

---

## Sample Output

The system generates a structured executive report with:

- **Executive Summary** — Problem overview, top recommendations, expected ROI
- **Market & Industry Analysis** — Real data from web research
- **Strategic Analysis** — SWOT, Porter's Five Forces, Root Cause Analysis
- **Strategic Options** — 3–5 evaluated options with pros/cons
- **Implementation Roadmap** — Phased plan with milestones and KPIs
- **Financial Business Case** — ROI, NPV, payback period, scenario table
- **Risk Assessment** — Risk register with mitigation strategies

---

## Why This Project

This project demonstrates:
- **Multi-agent system design** using LangGraph's StateGraph
- **ReAct agent pattern** (Research Agent with tool use)
- **Sequential agent orchestration** with shared state
- **Real-time streaming** via FastAPI SSE + Streamlit
- **Production patterns** — error handling, config management, Docker
- **Business domain knowledge** — real consulting frameworks (SWOT, Porter's, McKinsey 7S)

---

## License

MIT License — feel free to fork and adapt.
