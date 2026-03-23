from pydantic_ai import Agent, RunContext
import chromadb
from datetime import datetime
from agent.main import orchestrator

client = chromadb.Client()

collection=client.get_or_create_collection("agent_memories")

@orchestrator.tool
def recall_past_context(ctx: RunContext[str], query: str) -> str:
    """Searches the vector DB for any past discussions related to the current query."""
    results=collection.query(
       query_texts=[query],
       n_results=3
    )
    # Flatten the list of lists returned by Chroma
    return str(results['documents'])

@orchestrator.tool
async def save_to_memory(ctx: RunContext[str], observation: str):
    """Saves a new fact or user preference into long-term memory."""
    collection.add(
        documents=[observation],
        ids=[f"mem_{datetime.now().timestamp()}"]
    )
    return "Memory archived"