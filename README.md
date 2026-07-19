<div align="center">

# 🔬 ResearchMind

### Multi-Agent AI Research System

A multi-agent research pipeline powered by **LangChain**, **LangGraph**, and **Groq** that automates the entire research workflow — from web search to report generation and quality review.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com)

---

</div>

## 📋 Overview

ResearchMind orchestrates **four specialized AI agents** that collaborate in a sequential pipeline to produce comprehensive, high-quality research reports on any topic:

| Agent | Role | Description |
|-------|------|-------------|
| 🔍 **Search Agent** | Discovery | Searches the web via Tavily API for recent, reliable information |
| 📄 **Reader Agent** | Extraction | Scrapes and extracts clean content from the most relevant sources |
| ✍️ **Writer Chain** | Synthesis | Drafts a structured research report with findings, analysis, and sources |
| 🧐 **Critic Chain** | Review | Evaluates the report quality, scores it, and provides actionable feedback |

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   User Input (Topic)                │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│  🔍 Search Agent (LangGraph ReAct Agent)            │
│  └─ Tool: Tavily Web Search                         │
│  └─ Returns: Titles, URLs, Snippets                 │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│  📄 Reader Agent (LangGraph ReAct Agent)            │
│  └─ Tool: URL Scraper (BeautifulSoup)               │
│  └─ Returns: Cleaned text content (up to 3000 chars)│
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│  ✍️ Writer Chain (LangChain Prompt → LLM → Parser)  │
│  └─ Generates: Structured research report           │
│  └─ Sections: Intro, Key Findings, Conclusion       │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│  🧐 Critic Chain (LangChain Prompt → LLM → Parser)  │
│  └─ Outputs: Score (X/10), Strengths, Improvements  │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│              📝 Final Report + Feedback              │
└─────────────────────────────────────────────────────┘
```

## ⚙️ Tech Stack

- **LLM Provider** — [Groq](https://groq.com) (LLaMA 3.3 70B Versatile)
- **Agent Framework** — [LangGraph](https://github.com/langchain-ai/langgraph) (ReAct agents)
- **Chain Framework** — [LangChain](https://github.com/langchain-ai/langchain) (prompt templates, output parsers)
- **Web Search** — [Tavily API](https://tavily.com)
- **Web Scraping** — BeautifulSoup4 + Requests
- **Frontend** — [Streamlit](https://streamlit.io)
- **Environment Management** — python-dotenv

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- [Groq API key](https://console.groq.com/keys) (free tier available)
- [Tavily API key](https://app.tavily.com) (free tier available)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/16jayendrasingh-star/Multi-agent-RAG.git
   cd Multi-agent-RAG
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install streamlit torchvision
   ```

4. **Set up environment variables**

   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   ```

### Running the App

**Streamlit Web UI** (recommended):
```bash
streamlit run app.py
```
The app will open at `http://localhost:8501`

**CLI Mode** (terminal-based):
```bash
python pipeline.py
```

## 📁 Project Structure

```
Multi-agent-RAG/
├── app.py              # Streamlit web application with custom UI
├── agents.py           # Agent & chain definitions (Search, Reader, Writer, Critic)
├── tools.py            # Custom tools (Tavily search, URL scraper)
├── pipeline.py         # CLI-based research pipeline runner
├── requirements.txt    # Python dependencies
├── .env                # API keys (not tracked by git)
└── .gitignore          # Git ignore rules
```

## 🖥️ Screenshots

### Research Interface
The app features a professional dark-themed UI with a centered layout, teal/green accent colors, and a real-time pipeline status tracker.

### Pipeline in Action
1. Enter any research topic
2. Click **"Start Research Pipeline"**
3. Watch as each agent processes in sequence
4. View the final report and critic feedback
5. Download the report as a `.md` file

## 🔧 Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | API key for Groq LLM inference | ✅ |
| `TAVILY_API_KEY` | API key for Tavily web search | ✅ |

The default LLM model is `llama-3.3-70b-versatile` with `temperature=0` for deterministic outputs. You can modify this in `agents.py`.

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">

**Built with ❤️ using LangChain, LangGraph & Streamlit**

</div>
