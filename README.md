<p align="center">
  <img src="assets/banner.svg" alt="ResearchMind — Multi-Agent AI Research Pipeline" width="100%">
</p>

<p align="center">
  <a href="https://multi-agent-rag-by-jayendra.streamlit.app/">
    <img src="https://img.shields.io/badge/Live_Demo-Streamlit_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit App">
  </a>
  <a href="https://python.org">
    <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  </a>
  <a href="https://github.com/langchain-ai/langgraph">
    <img src="https://img.shields.io/badge/LangGraph-Agents-0D9488?style=for-the-badge&logo=langchain&logoColor=white" alt="LangGraph">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License">
  </a>
</p>

---

## Overview

> **Note on architecture:** Despite the repository name, ResearchMind implements a **live web-search and URL-scraping multi-agent pipeline** (rather than vector-store document indexing).

ResearchMind orchestrates four stages sequentially:

| Stage | Component | Responsibility |
|-------|-----------|----------------|
| 1 | **Search Agent** (`LangGraph` ReAct) | Queries Tavily Search for recent URLs and snippets |
| 2 | **Reader Agent** (`LangGraph` ReAct) | Fetches and extracts visible text (up to 3,000 chars) via BeautifulSoup |
| 3 | **Writer Chain** (`LangChain` LCEL) | Synthesizes gathered findings and URLs into a structured report |
| 4 | **Critic Chain** (`LangChain` LCEL) | Scores the report (`X/10`) and returns concrete improvement feedback |

---

## Architecture

```
User Topic
   │
   ▼
Search Agent (Tavily Web Search) ──▶ URLs & Snippets
   │
   ▼
Reader Agent (requests + BeautifulSoup) ──▶ Cleaned Source Text
   │
   ▼
Writer Chain (Groq LLaMA 3.3 70B) ──▶ Structured Markdown Report
   │
   ▼
Critic Chain (Groq LLaMA 3.3 70B) ──▶ Score + Strengths + Critique
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- A [Groq API key](https://console.groq.com/keys)
- A [Tavily API key](https://app.tavily.com)

### Installation

```bash
git clone https://github.com/16jayendrasingh-star/Multi-agent-RAG.git
cd Multi-agent-RAG
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Option 1: Streamlit Web UI (BYOK Sidebar)

```bash
streamlit run app.py
```

Open `http://localhost:8501` and enter your Groq and Tavily API keys in the sidebar (held in browser session state only).

### Option 2: CLI Mode

```bash
cp .env.example .env
# Add GROQ_API_KEY and TAVILY_API_KEY to .env
python pipeline.py --topic "Autonomous multi-rotor navigation with onboard vision"
```

Or run `python pipeline.py` to enter a topic interactively.

---

## Project Structure

```
Multi-agent-RAG/
├── assets/banner.svg         # Repository header graphic
├── tests/                    # Unit tests (mocked LLM & web requests)
├── app.py                    # Streamlit web interface
├── agents.py                 # LLM, ReAct agent, and LCEL chain factories
├── tools.py                  # Tavily search tool & BeautifulSoup URL scraper
├── pipeline.py               # CLI research pipeline runner
├── requirements.txt          # Runtime dependencies
├── requirements-dev.txt      # Test & lint dependencies
├── .env.example              # Environment variable template
└── LICENSE                   # MIT License
```

---

## Testing & Linting

```bash
pip install -r requirements-dev.txt
pytest -v
ruff check .
```

---

## Acknowledgments

- Originally based on the multi-agent research prototype by **Akarsh Vyas** ([AkarshVyas/Multi-agent-research-system](https://github.com/AkarshVyas/Multi-agent-research-system), initial commit `122e915`).
- Extended by **Jayendra Singh** with the Streamlit BYOK web interface, LangGraph agent factories, repaired CLI runner, HTML output escaping, dependency cleanup, and unit tests.

## License

Licensed under the [MIT License](LICENSE).
