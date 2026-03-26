import uvicorn
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from agent.main import bull_agent, bear_agent
from agent.durable_main import run_durable_debate
import datetime 
import time
import chromadb
from chromadb.config import settings
# Internal Imports
from agent.main import stream_debate_and_record, OutputType
from models.enigin import get_db, engine
from models.chat import Stock, Base
from contextlib import asynccontextmanager
from agent.watchdog import monitor_watchlist
import asyncio

# Initialize Database Tables
Base.metadata.create_all(engine)

app = FastAPI(title="AI Stock Market Agent - 2026 Edition", lifespan=lifespan)

class Query(BaseModel):
    stock: str

@app.get("/")
def health_check():
    return {"status": "active", "agent": "PydanticAI-Stock-Orchestrator"}

@app.post("/query-agent/stream")
async def query_agent_stream(query: Query, db: Session = Depends(get_db), model: str="gpt-4o"):
    """
    Streams the agentic debate in real-time and saves to DB.
    Usage: EventSource or fetch() on frontend.
    """
    ticker = query.stock.upper()
    
    # We return a StreamingResponse to keep the connection open
    return StreamingResponse(
        stream_debate_and_record(ticker, db, model),
        media_type="text/event-stream"
    )

@app.post("/query-agent/static", response_model=OutputType)
async def query_agent_static(query: Query, db: Session = Depends(get_db)):
    """
    Standard non-streaming endpoint for legacy support.
    """
    from agent.main import orchestrator, bull_agent, bear_agent
    import asyncio
    
    ticker = query.stock.upper()
    
    # Check cache first
    existing = db.query(Stock).filter(Stock.ticker == ticker).order_by(Stock.timestamp.desc()).first()
    if existing and (datetime.datetime.now() - existing.timestamp).seconds < 3600:
        # If record is less than an hour old, return it (simplified logic)
        return {
            "ticker": ticker,
            "bull_case": "Cached",
            "bear_case": "Cached",
            "risk_score": int(existing.sentiment_score),
            "final_recommendation": "Using cached data from database."
        }

    # Otherwise run full debate (Non-streaming version)
    bull_res, bear_res = await asyncio.gather(
        bull_agent.run(f"Why buy {ticker}?"),
        bear_agent.run(f"Why sell {ticker}?")
    )
    
    final_input = f"TICKER: {ticker}\nBULL: {bull_res.data}\nBEAR: {bear_res.data}"
    result = await orchestrator.run(final_input)
    
    return result.data
@app.post("/query-agent/durable")
async def query_agent_durable(query: Query):
    # This now runs as a DBOS workflow
    result = await run_durable_debate(query.stock)
    return result
if __name__ == "__main__":
    # In 2026, we use host 0.0.0.0 for easier containerization/cloud deployment
    uvicorn.run(app, host="0.0.0.0", port=8000)
def get_vector_client():
    for i in range(10):
        try:
            client=chromadb.HttpClient(host="vector-db", port=8000)
            client.heartbeat()
            print("Connected to vector db")
            return client
        except Exception:
            print(f"Waiting for Vector DB... (Attempt {i+1}/10)")
            time.sleep(3)
    raise Exception('Could not connect to vector db after 30 seconds')

@asynccontextmanager
async def lifespan(app: FastAPI):
    watchlist=["DXY", "NVD", "TSLA"]

    task=asyncio.create_task(monitor_watchlist(next(get_db()), watchlist))
    yield

    task.cancel()
app = FastAPI(title="AI Stock Market Agent - 2026 Edition", lifespan=lifespan)