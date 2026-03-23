import os
from pydantic_ai import RunContext
from tavily import TavilyClient

tavily=TavilyClient(os.getenv("TAVILY_API_KEY"))

async def perform_deep_research(ctx: RunContext[str], query: str):
    """Searches the live web for niche rumors, sentiment, and specialized analysis."""
    # We ask for 'advanced' search to get better financial context
    search_result=tavily.search(query=query, search_depth="advanced", max_results=5)

    return [
        {"title": r["title"], "content": r["content"], "url": r["url"]}
        for r in search_result["results"]
    ]
