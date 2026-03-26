from pydantic_ai import Agent
from dotenv import load_dotenv
from pydantic import BaseModel
from market_api.fore import market_live, finnhub_news_stream, finnhub_press_conferences
from agent.vision import analyze_visual_data
from market_api.technical import get_technical_indicators
from fastapi import File
from market_api.research import perform_deep_research

load_dotenv()

class InputType(BaseModel):
    query: str


async def bear_agent(ticker: str, image: File=None, context: str=None)-> dict:
    agent=Agent(
        'openai:gpt-4o-mini',
        context=context,
        system_prompt="You are a 'Bear' Market Skeptic. Your job is to find risks, overvaluations, and potential pitfalls for any stock.",
        tools=[market_live, finnhub_news_stream, finnhub_press_conferences, get_technical_indicators, analyze_visual_data,perform_deep_research]

    )
    return await agent.run(f"Why should I avoid {ticker} today?")


    
