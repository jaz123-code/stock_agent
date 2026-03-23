import asyncio
import json
import datetime
from typing import AsyncGenerator
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from fastapi import File, UploadFile
from pydantic_ai import UsageLimits
# Import your existing agents and models
from agent.bull_agent import bull_agent
from agent.berish_agent import bear_agent
from agent.auditor import get_dynamic_bias_adjustment
from agent.risk_guardian import get_risk_gaudrails
from agent.vision import analyze_visual_data
import logfire
from stocks_agent.main import app
from models.chat import Stock
from pydantic_ai.durable_exe.dbos import DBOSAgent
from dbos import DBOS, DBOSConfig

#configure logfire
logfire.configure()
logfire.instrument_fastapi(app)

#intilize dbos
dbos_config: DBOSConfig={
    'name': 'stocks_agent_v4',
    'system_database_url': 'sqlite:///./users.db'

}
DBOS(config=dbos_config)
# Define the structured result we expect from the orchestrator
class OutputType(BaseModel):
    ticker: str
    bull_case: str = Field(description="The strongest positive arguments")
    bear_case: str = Field(description="The strongest negative risks")
    risk_score: int = Field(ge=1, le=10, description="1 is safe, 10 is extreme risk")
    final_recommendation: str

# The Main Orchestrator Agent
orchestrator = Agent(
    'openai:gpt-4o', # Default model, can be overridden in run
    result_type=OutputType,
    system_prompt=(
        "You are a Senior Investment Committee Chair. Review the following Bull and Bear reports. "
        "Synthesize them into a balanced investment verdict. You MUST provide a clear risk score."
    )
)
durable_agent=DBOSAgent(orchestrator)

async def stream_debate_and_record(ticker: str, db: Session, model: str, image: UploadFile | None = None) -> AsyncGenerator[str, None]:
    """
    Runs the Bull/Bear debate in parallel, streams the synthesis to the user,
    and saves the final result to the database.
    """
    print(f"--- Starting Live Analysis for {ticker} ---")
    
    # 1. Fetch reports and visual data in parallel
    bias_task = get_dynamic_bias_adjustment(ticker, db)
    bull_task = bull_agent(ticker)
    bear_task = bear_agent(ticker)
    risk_task = get_risk_gaudrails(ticker, 0.0)
    vision_task = analyze_visual_data(image.filename) if image else asyncio.sleep(0, result=None)
    limits=UsageLimits(
        requests_limit=10,
        request_tokens_limit=50000,
        response_tokens_limit=10000
    )
    
    bias_instruction, bull_res, bear_res, risk_guardrails, vision_res = await asyncio.gather(
        bias_task, bull_task, bear_task, risk_task, vision_task
    )
    
    final_input = f"""
    AUDITOR INSTRUCTION: {bias_instruction}
    TICKER: {ticker}
    BULL REPORT: {bull_res.data}
    BEAR REPORT: {bear_res.data}
    RISK GUARDRAILS: {risk_guardrails}
    VISUAL ANALYSIS: {vision_res if vision_res else 'No image provided'}
    """
    try:
        # 2. Use run_stream to provide immediate feedback
        async with  durable_agent.run_stream(final_input,limits,deps=db, model=model) as result:
            # Stream the text chunks as they are generated
            async for chunk in result.stream_text(delta=True):
                # Wrap in SSE format for the frontend
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            # 3. After the stream ends, retrieve the fully validated Pydantic object
            final_verdict: OutputType = await result.get_data()

            # 4. Save the finalized data to the Database
            try:
                new_record = Stock(
                    ticker=final_verdict.ticker,
                    sentiment_score=float(final_verdict.risk_score),
                    timestamp=datetime.datetime.now(datetime.timezone.utc),
                    # Store the full recommendation text as the prediction
                    prediction_price=0.0  # Or extract a target price if your model provides one
                )
                db.add(new_record)
                db.commit()
                print(f"Successfully recorded verdict for {ticker}")
            except Exception as e:
                print(f"Database Error: {e}")
                db.rollback()

            # Final signal to the frontend
            yield "data: [DONE]\n\n"
    except Exception as e:
        error_message = {
           "ticker": ticker,
           "final_recommendation": "Analysis halted: Budget reached. Please check manual logs.",
           "error": str(e)
        }
        yield f"data: {json.dumps(error_message)}\n\n"
        yield "data: [DONE]\n\n"