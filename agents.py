"""Agent and chain factory definitions for the ResearchMind pipeline."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from tools import create_web_search_tool, scrape_url

DEFAULT_MODEL = "llama-3.3-70b-versatile"

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])


def _require_key(value: str, label: str) -> str:
    """Validate that a required API key is non-empty."""
    cleaned = (value or "").strip()
    if not cleaned:
        raise ValueError(f"{label} is required and cannot be empty.")
    return cleaned


def get_llm(groq_api_key: str, model: str = DEFAULT_MODEL) -> ChatGroq:
    """Create a deterministic ChatGroq LLM instance with the given API key."""
    key = _require_key(groq_api_key, "Groq API key")
    return ChatGroq(model=model, temperature=0, api_key=key)


def build_search_agent(groq_api_key: str, tavily_api_key: str):
    """Build the LangGraph ReAct search agent backed by Tavily search."""
    llm = get_llm(groq_api_key)
    tavily_key = _require_key(tavily_api_key, "Tavily API key")
    web_search = create_web_search_tool(tavily_key)
    return create_react_agent(model=llm, tools=[web_search])


def build_reader_agent(groq_api_key: str):
    """Build the LangGraph ReAct reader agent backed by the URL scraper tool."""
    llm = get_llm(groq_api_key)
    return create_react_agent(model=llm, tools=[scrape_url])


def get_writer_chain(groq_api_key: str):
    """Create the report-synthesis chain."""
    llm = get_llm(groq_api_key)
    return writer_prompt | llm | StrOutputParser()


def get_critic_chain(groq_api_key: str):
    """Create the report-evaluation critic chain."""
    llm = get_llm(groq_api_key)
    return critic_prompt | llm | StrOutputParser()
