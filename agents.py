from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import create_web_search_tool, scrape_url


# ── Prompt templates (shared across all users) ──────────────────────────────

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


# ── Factory functions (accept user-provided API keys) ────────────────────────

def get_llm(groq_api_key: str):
    """Create a ChatGroq LLM instance with the user-provided API key."""
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=groq_api_key)


def build_search_agent(groq_api_key: str, tavily_api_key: str):
    """Build the search agent with user-provided keys."""
    llm = get_llm(groq_api_key)
    web_search = create_web_search_tool(tavily_api_key)
    return create_react_agent(
        model=llm,
        tools=[web_search]
    )


def build_reader_agent(groq_api_key: str):
    """Build the reader agent with the user-provided Groq key."""
    llm = get_llm(groq_api_key)
    return create_react_agent(
        model=llm,
        tools=[scrape_url]
    )


def get_writer_chain(groq_api_key: str):
    """Create the writer chain with the user-provided Groq key."""
    llm = get_llm(groq_api_key)
    return writer_prompt | llm | StrOutputParser()


def get_critic_chain(groq_api_key: str):
    """Create the critic chain with the user-provided Groq key."""
    llm = get_llm(groq_api_key)
    return critic_prompt | llm | StrOutputParser()
