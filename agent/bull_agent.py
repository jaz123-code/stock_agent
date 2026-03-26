from pydantic_ai import Agent
from dotenv import load_dotenv
from pydantic import BaseModel
from fastapi import File
from market_api.fore import market_live, finnhub_news_stream, finnhub_press_conferences
from agent.vision import analyze_visual_data
from agent.optimizer import StrategyUpdate
from sqlalchemy.orm import Session
from pydantic import BaseModel, RunContext
from market_api.research import perform_deep_research





load_dotenv()

class InputType(BaseModel):
    query: str

async def bull_agent(ticker: str, image: File = None, context: str = None3):
    agent=Agent(
        'openai:gpt-4o-mini',
        context=context,
        system_prompt="You are a 'Bull' Market Analyst. Your job is to find the most optimistic, growth-oriented reasons to invest in a stock.",
        tools=[market_live, finnhub_news_stream, finnhub_press_conferences, analyze_visual_data, perform_deep_research]
    )
    return await agent.run(f"Why should I buy {ticker} today?")
@bull_agent.instructions
async def get_dynamic_instruction(ctx: RunContext[Session]):
    latest_tweak=ctx.deps.query(StrategyUpdate).order_by(StrategyUpdate.timestamp.desc()).first()
