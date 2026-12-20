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
  <a href="https://github.com/16jayendrasingh-star/Multi-agent-RAG/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/16jayendrasingh-star/Multi-agent-RAG/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI" alt="CI Status">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License">
  </a>
</p>

<p align="center">
  <strong>Turn a topic prompt into a sourced Markdown report and self-critique in one command—or in your browser with BYOK keys.</strong>
</p>

```bash
python pipeline.py --topic "Autonomous multi-rotor navigation with onboard vision"
```

---

## The Problem

Drafting a quick technical brief normally means jumping across search tabs, skimming raw pages, pasting notes into a summary, and manually checking what is missing. ResearchMind chains those four steps into a reproducible **LangGraph + Groq + Tavily** workflow with both a Streamlit UI and a scriptable CLI.

> **Architecture note:** Despite the repository name, this project performs **live web search and URL scraping**—it does *not* implement a vector database or document-chunk RAG index.

---

## Pipeline Stages

| # | Stage | Implementation | Input → Output |
| :-: | :--- | :--- | :--- |
| 1 | **Search Agent** | `LangGraph` ReAct + Tavily (`max_results=5`) | Topic → Titles, URLs & 300-char snippets |
| 2 | **Reader Agent** | `LangGraph` ReAct + `requests` / BeautifulSoup | Top URL → Cleaned visible text (capped at 3,000 chars) |
| 3 | **Writer Chain** | `LangChain` LCEL + Groq `llama-3.3-70b-versatile` | Search + scraped text → Structured Markdown report |
| 4 | **Critic Chain** | `LangChain` LCEL + Groq `llama-3.3-70b-versatile` | Draft report → `X/10` score, strengths, gaps & verdict |

---

## Quickstart

### Prerequisites

- Python 3.10+
- [Groq API key](https://console.groq.com/keys) and [Tavily API key](https://app.tavily.com)

### Install

```bash
git clone https://github.com/16jayendrasingh-star/Multi-agent-RAG.git
cd Multi-agent-RAG
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### Run

- **Web UI (BYOK sidebar, keys stay in browser session state):**
  ```bash
  streamlit run app.py
  ```
- **CLI mode:**
  ```bash
  cp .env.example .env   # fill in GROQ_API_KEY and TAVILY_API_KEY
  python pipeline.py --topic "Your research topic"
  ```

---

## Project Structure

```
Multi-agent-RAG/
├── assets/banner.svg                 # Header banner & 4-stage diagram
├── tests/
│   ├── conftest.py                   # Optional offline stubs when LLM SDKs aren't installed
│   ├── test_agents_and_pipeline.py   # API-key validation & 4-stage orchestration tests
│   └── test_tools.py                 # Search formatting, scheme guard & HTML stripping tests
├── app.py                            # Streamlit BYOK web interface
├── agents.py                         # LLM, ReAct agent & LCEL chain factories
├── tools.py                          # Tavily search & URL scraper tools
├── pipeline.py                       # Argparse / interactive CLI runner
├── requirements.txt                  # Runtime dependencies
├── requirements-dev.txt              # Test & lint dependencies
├── .env.example                      # API key template
└── LICENSE                           # MIT License
```

## Testing & Linting

```bash
pip install -r requirements-dev.txt
pytest -v
ruff check .
```

All **8 unit tests** run with mocked LLM/search clients—no API keys or network calls needed.

---

## Design Trade-offs & Known Limitations

- **Single-page deep read:** The reader agent scrapes one top URL and truncates text at 3,000 characters to stay within fast Groq context budgets.
- **No persistence or citation verification:** Reports are downloadable as `.md` files; there is no vector store, multi-turn memory, or automated fact-checking against source passages.
- **Sequential execution:** All four stages run synchronously per request (`temperature=0`).

## Acknowledgments

- Originally based on the multi-agent research prototype by **Akarsh Vyas** ([AkarshVyas/Multi-agent-research-system](https://github.com/AkarshVyas/Multi-agent-research-system), initial commit `122e915`).
- Extended by **Jayendra Singh** with the Streamlit BYOK web interface, LangGraph agent factories, repaired CLI runner, HTML output escaping (`html.escape`), dependency cleanup, and unit tests.

## License

Licensed under the [MIT License](LICENSE).
