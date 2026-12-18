"""Unit tests for search and scraping tools."""

from unittest.mock import MagicMock, patch

import pytest

import tools


def _call_tool(tool_obj, *args, **kwargs):
    fn = getattr(tool_obj, "func", tool_obj)
    return fn(*args, **kwargs)


def test_create_web_search_tool_rejects_empty_key():
    with pytest.raises(ValueError, match="Tavily API key"):
        tools.create_web_search_tool("   ")


def test_web_search_formats_results_and_handles_empty():
    mock_client = MagicMock()
    mock_client.search.return_value = {
        "results": [
            {
                "title": "Sample Paper",
                "url": "https://example.com/paper",
                "content": "A" * 400,
            }
        ]
    }

    with patch.object(tools, "TavilyClient", return_value=mock_client):
        search_tool = tools.create_web_search_tool("tvly-test")
        output = _call_tool(search_tool, "robotics")
        assert "Title: Sample Paper" in output
        assert "URL: https://example.com/paper" in output
        assert len(output.split("Snippet: ")[1].strip()) == 300

        mock_client.search.return_value = {"results": []}
        assert _call_tool(search_tool, "empty") == "No search results found."


def test_scrape_url_rejects_non_http_schemes():
    result = _call_tool(tools.scrape_url, "file:///etc/passwd")
    assert "Invalid URL" in result


def test_scrape_url_strips_boilerplate_tags():
    fake_resp = MagicMock()
    fake_resp.text = (
        "<html><body><nav>Menu</nav><script>alert(1)</script>"
        "<main><h1>Title</h1><p>Useful body text</p></main>"
        "<footer>Copyright</footer></body></html>"
    )
    fake_resp.raise_for_status = MagicMock()

    with patch.object(tools.requests, "get", return_value=fake_resp) as mock_get:
        out = _call_tool(tools.scrape_url, "https://example.com/article")

    mock_get.assert_called_once()
    assert "Useful body text" in out
    assert "alert(1)" not in out
    assert "Menu" not in out
    assert "Copyright" not in out
