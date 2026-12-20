"""CLI-based research pipeline runner — executes all four stages sequentially."""

import argparse
import os

from dotenv import load_dotenv

from agents import (
    build_reader_agent,
    build_search_agent,
    get_critic_chain,
    get_writer_chain,
)


def resolve_api_keys(
    groq_api_key: str | None = None,
    tavily_api_key: str | None = None,
) -> tuple[str, str]:
    """Load Groq and Tavily API keys from explicit arguments or environment variables."""
    load_dotenv()
    groq = (groq_api_key or os.getenv("GROQ_API_KEY") or "").strip()
    tavily = (tavily_api_key or os.getenv("TAVILY_API_KEY") or "").strip()

    missing = []
    if not groq:
        missing.append("GROQ_API_KEY")
    if not tavily:
        missing.append("TAVILY_API_KEY")
    if missing:
        raise ValueError(
            f"Missing required environment variable(s): {', '.join(missing)}. "
            "Set them in your environment or .env file."
        )
    return groq, tavily


def run_research_pipeline(
    topic: str,
    groq_api_key: str | None = None,
    tavily_api_key: str | None = None,
    verbose: bool = True,
) -> dict[str, str]:
    """Execute search, reader, writer, and critic stages for a research topic."""
    cleaned_topic = (topic or "").strip()
    if not cleaned_topic:
        raise ValueError("Research topic cannot be empty.")

    groq, tavily = resolve_api_keys(groq_api_key, tavily_api_key)
    state: dict[str, str] = {}

    if verbose:
        print("\n" + "=" * 50)
        print("Step 1/4 — Search agent is gathering sources...")
        print("=" * 50)

    search_agent = build_search_agent(groq, tavily)
    search_result = search_agent.invoke({
        "messages": [
            ("user", f"Find recent, reliable and detailed information about: {cleaned_topic}")
        ]
    })
    state["search_results"] = search_result["messages"][-1].content
    if verbose:
        print("\nSearch results:\n", state["search_results"])

    if verbose:
        print("\n" + "=" * 50)
        print("Step 2/4 — Reader agent is extracting source content...")
        print("=" * 50)

    reader_agent = build_reader_agent(groq)
    reader_result = reader_agent.invoke({
        "messages": [
            (
                "user",
                (
                    f"Based on the following search results about '{cleaned_topic}', "
                    "pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{state['search_results'][:800]}"
                ),
            )
        ]
    })
    state["scraped_content"] = reader_result["messages"][-1].content
    if verbose:
        print("\nScraped content:\n", state["scraped_content"])

    if verbose:
        print("\n" + "=" * 50)
        print("Step 3/4 — Writer chain is drafting the report...")
        print("=" * 50)

    research_combined = (
        f"SEARCH RESULTS:\n{state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
    )
    writer_chain = get_writer_chain(groq)
    state["report"] = writer_chain.invoke({
        "topic": cleaned_topic,
        "research": research_combined,
    })
    if verbose:
        print("\nFinal Report:\n", state["report"])

    if verbose:
        print("\n" + "=" * 50)
        print("Step 4/4 — Critic chain is reviewing the report...")
        print("=" * 50)

    critic_chain = get_critic_chain(groq)
    state["feedback"] = critic_chain.invoke({"report": state["report"]})
    if verbose:
        print("\nCritic Review:\n", state["feedback"])

    return state


def main() -> None:
    """CLI entry point supporting `--topic` or interactive prompt input."""
    parser = argparse.ArgumentParser(description="Run the ResearchMind CLI pipeline.")
    parser.add_argument("-t", "--topic", help="Research topic to investigate")
    args = parser.parse_args()

    topic = args.topic or input("\nEnter a research topic: ")
    run_research_pipeline(topic)


if __name__ == "__main__":
    main()
