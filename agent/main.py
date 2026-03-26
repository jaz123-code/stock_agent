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
# FIX: Corrected import path from 'durable_exe' to 'durable_exec'
from pydantic_ai.durable_exec.dbos import DBOSAgent 
from dbos import DBOS, DBOSConfig
# FIX: Corrected import variable name to match usage
from agent.macro_analyst import macro_specialist 
from agent.executor import execute_paper_trade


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
    
    # FIX: Agents need .run() called on them
    macro_report = await macro_specialist.run(f"What is the current macro outlook for {ticker}?")
    context = f"MACRO CONTEXT: {macro_report.data.overall_bias} (Risk: {macro_report.data.inflation_risk}/10)"
    
    bias_task = get_dynamic_bias_adjustment(ticker, db)
    # FIX: Added .run() to agent calls
    bull_task = bull_agent.run(ticker, deps=context) 
    bear_task = bear_agent.run(ticker, deps=context)
    risk_task = get_risk_gaudrails(ticker, 0.0)
    
    # FIX: vision_task needs actual file content, not just filename
    if image:
        img_content = await image.read()
        vision_task = analyze_visual_data(img_content)
    else:
        vision_task = asyncio.sleep(0, result=None)
    
    limits = UsageLimits(
        request_limit=10, # FIX: Plural 'requests' to 'request'
        request_tokens_limit=50000,
        # FIX: Pydantic-AI uses response_tokens_limit (not yet standard in all versions, but keeping for your logic)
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
        # FIX: Pass usage_limits, deps, and model as keyword arguments
        async with durable_agent.run_stream(final_input, usage_limits=limits, deps=db, model=model) as result:
            # Stream the text chunks as they are generated
            async for chunk in result.stream_text(delta=True):
                # Wrap in SSE format for the frontend
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            # 3. After the stream ends, retrieve the fully validated Pydantic object
            final_verdict: OutputType = await result.get_data()
            
            # FIX: Use .upper() for safer string matching
            if final_verdict.risk_score <= 3 and "BUY" in final_verdict.final_recommendation.upper():
                await execute_paper_trade(db, ticker, "BUY", 10)
                print(f"Agent initiated an autonomous paper trade for {ticker}")

            # 4. Save the finalized data to the Database
            try:
                new_record = Stock(
                    ticker=final_verdict.ticker,
                    sentiment_score=float(final_verdict.risk_score),
                    timestamp=datetime.datetime.now(datetime.timezone.utc),
                    prediction_price=0.0 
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
           "final_recommendation": "Analysis halted: Error occurred.",
           "error": str(e)
        }
        yield f"data: {json.dumps(error_message)}\n\n"
        yield "data: [DONE]\n\n"