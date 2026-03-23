from pydantic_ai import Agent, RunContext
from sqlalchemy.orm import Session
from models.portfolio import portfolio
from agent.main import orchestrator


rebalancer_agent=Agent(
    'openai:gpt-4o',
    system_prompt="""You are the Portfolio Rebalancer. Compare current holdings 
    to the new Risk Score. If Risk > 7, suggest 'Selling' 20%. If Risk < 3 
    and we have cash, suggest 'Buying' more."""
)
@rebalancer_agent.tool
def get_current_holdings(ctx: RunContext[Session]):
    db = ctx.deps
    holdings = db.query(portfolio).all()
    return {h.ticker: h.shares for h in holdings}
@orchestrator.tool
async def suggest_rebalance(ticker: str, risk_score: int, db:Session):
    prompt=f"The new analysis for {ticker} shows a Risk Score of {risk_score}"
    result =await rebalancer_agent.run(prompt, deps=db)
    return result.data
