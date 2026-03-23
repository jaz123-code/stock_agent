from pydantic import BaseModel, RunContext
from pydantic_ai import Agent
from sqlalchemy.orm import Session
from models.chat import Stock
import uuid

class StrategyUpdate(BaseModel):
    new_bull_instruction: str
    new_bear_instruction: str
    confidence_delta: float

optimizer_agent=Agent(
    'openai:gpt-4o',
    result_type=StrategyUpdate,
    system_prompt="""You are the Meta-Optimizer. Review the Auditor's report 
    and rewrite the sub-agents' instructions to prevent repeat mistakes."""
)

async def optim_agent(db: Session):
    record=db.query(Stock).order_by(Stock.timestamp.desc()).first()
    if not record:
        return
    ticker=record.ticker
    prediction_price=record.prediction_price
    sentiment_score=record.sentiment_score
    actual_price_at_review=record.actual_price_at_review
    was_correct=record.was_correct
    
    optimizer_input = (
        f"Ticker: {ticker}, Predicted Price: {prediction_price}, "
        f"Sentiment Score: {sentiment_score}, Actual Price: {actual_price_at_review}, "
        f"Was Correct: {was_correct}. Analyze this performance and optimize instructions."
    )
    result = await optimizer_agent.run(optimizer_input)
    new_record=StrategyUpdate(
        id=uuid.uuid4(),
        new_bull_instruction=result.data.new_bull_instruction,
        new_bear_instruction=result.data.new_bear_instruction,
        confidence_delta=result.data.confidence_delta
    )
    db.add(new_record)
    db.commit()

    return result.data
