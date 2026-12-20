"""Unit tests for agent factories and CLI research pipeline."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

import agents
import pipeline


def test_agent_factories_require_non_empty_keys():
    with pytest.raises(ValueError, match="Groq API key"):
        agents.get_llm("")
    with pytest.raises(ValueError, match="Tavily API key"):
        agents.build_search_agent("gsk_valid", "")
    with pytest.raises(ValueError, match="Groq API key"):
        agents.build_reader_agent("  ")


def test_resolve_api_keys_validates_missing(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    with (
        patch.object(pipeline, "load_dotenv", return_value=False),
        pytest.raises(ValueError, match="GROQ_API_KEY, TAVILY_API_KEY"),
    ):
        pipeline.resolve_api_keys()


def test_run_research_pipeline_rejects_empty_topic():
    with pytest.raises(ValueError, match="cannot be empty"):
        pipeline.run_research_pipeline("   ", groq_api_key="gsk", tavily_api_key="tvly")


def test_run_research_pipeline_executes_four_stages_in_order():
    search_agent = MagicMock()
    search_agent.invoke.return_value = {
        "messages": [SimpleNamespace(content="Found URL https://example.com")]
    }
    reader_agent = MagicMock()
    reader_agent.invoke.return_value = {
        "messages": [SimpleNamespace(content="Extracted source text")]
    }
    writer_chain = MagicMock()
    writer_chain.invoke.return_value = "# Report\nSummary"
    critic_chain = MagicMock()
    critic_chain.invoke.return_value = "Score: 9/10"

    with (
        patch.object(pipeline, "build_search_agent", return_value=search_agent) as mk_search,
        patch.object(pipeline, "build_reader_agent", return_value=reader_agent) as mk_reader,
        patch.object(pipeline, "get_writer_chain", return_value=writer_chain) as mk_writer,
        patch.object(pipeline, "get_critic_chain", return_value=critic_chain) as mk_critic,
    ):
        state = pipeline.run_research_pipeline(
            "ROS 2 Navigation",
            groq_api_key="gsk_test",
            tavily_api_key="tvly_test",
            verbose=False,
        )

    mk_search.assert_called_once_with("gsk_test", "tvly_test")
    mk_reader.assert_called_once_with("gsk_test")
    mk_writer.assert_called_once_with("gsk_test")
    mk_critic.assert_called_once_with("gsk_test")
    assert state == {
        "search_results": "Found URL https://example.com",
        "scraped_content": "Extracted source text",
        "report": "# Report\nSummary",
        "feedback": "Score: 9/10",
    }
