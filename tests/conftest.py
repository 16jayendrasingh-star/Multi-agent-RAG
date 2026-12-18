"""Test configuration and optional lightweight stubs for offline runs."""

import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _ensure_stub(name: str, builder) -> None:
    if importlib.util.find_spec(name) is None and name not in sys.modules:
        sys.modules[name] = builder()


def _install_offline_stubs() -> None:
    def make_pkg(name: str) -> types.ModuleType:
        mod = types.ModuleType(name)
        mod.__path__ = []
        return mod

    if importlib.util.find_spec("dotenv") is None and "dotenv" not in sys.modules:
        dotenv_mod = types.ModuleType("dotenv")
        dotenv_mod.load_dotenv = lambda *a, **kw: False
        sys.modules["dotenv"] = dotenv_mod

    if importlib.util.find_spec("tavily") is None and "tavily" not in sys.modules:
        tavily_mod = types.ModuleType("tavily")
        tavily_mod.TavilyClient = MagicMock()
        sys.modules["tavily"] = tavily_mod

    if importlib.util.find_spec("langchain_groq") is None and "langchain_groq" not in sys.modules:
        groq_mod = types.ModuleType("langchain_groq")
        groq_mod.ChatGroq = MagicMock()
        sys.modules["langchain_groq"] = groq_mod

    if importlib.util.find_spec("langgraph") is None and "langgraph" not in sys.modules:
        sys.modules["langgraph"] = make_pkg("langgraph")
        prebuilt = types.ModuleType("langgraph.prebuilt")
        prebuilt.create_react_agent = MagicMock()
        sys.modules["langgraph.prebuilt"] = prebuilt

    if importlib.util.find_spec("langchain_core") is None and "langchain_core" not in sys.modules:
        sys.modules["langchain_core"] = make_pkg("langchain_core")

        tools_mod = types.ModuleType("langchain_core.tools")
        tools_mod.tool = lambda fn: fn
        sys.modules["langchain_core.tools"] = tools_mod

        class _ChainNode:
            def __or__(self, other):
                return _ChainNode()

        prompts_mod = types.ModuleType("langchain_core.prompts")

        class _ChatPromptTemplate:
            @staticmethod
            def from_messages(msgs):
                return _ChainNode()

        prompts_mod.ChatPromptTemplate = _ChatPromptTemplate
        sys.modules["langchain_core.prompts"] = prompts_mod

        parsers_mod = types.ModuleType("langchain_core.output_parsers")
        parsers_mod.StrOutputParser = lambda: _ChainNode()
        sys.modules["langchain_core.output_parsers"] = parsers_mod


_install_offline_stubs()
