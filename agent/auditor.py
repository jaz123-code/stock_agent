from sqlalchemy.orm import Session
from models.chat import Stock
from pydantic_ai import Agent
from dotenv import load_dotenv
from market_api.fore import market_live, finnhub_news_stream, finnhub_press_conferences


load_dotenv()


# This agent looks at history and writes 'Rules' for the next run
auditor_agent = Agent(
    'openai:gpt-4o',
    system_prompt="""You are the Strategy Auditor. Analyze past prediction scores 
    against actual results. If we were too 'Bullish' or 'Bearish' in the past, 
    output a 1-sentence 'Adjustment Rule' for the next analysis.""",
    tools=[market_live, finnhub_news_stream, finnhub_press_conferences]

)

async def get_dynamic_bias_adjustment(ticker: str, db: Session) -> str:
    # 1. Fetch the last 3 records for this stock
    past_records = db.query(Stock).filter(Stock.ticker == ticker).limit(3).all()
    
    if not past_records:
        return "No past data. Proceed with standard neutral analysis."

    # 2. Ask the Auditor to summarize these into a 'Lesson'
    history_str = "\n".join([f"Risk Score: {r.sentiment_score}" for r in past_records])
    
    res = await auditor_agent.run(
        f"Here is our recent history for {ticker}:\n{history_str}\n"
        "Give me one specific instruction for today's debate."
    )
    return res.data