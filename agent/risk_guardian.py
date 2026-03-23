from pydantic_ai import Agent
from pydantic import BaseModel, Field

class RiskAssessment(BaseModel):
    max_allocation: float = Field(description="Max % of portfolio to invest")
    stop_loss_price: float = Field(description="The price at which to exit to prevent losses")
    volatility_warning: str = Field(description="Any urgent volatility alerts")

risk_gaurdian=Agent(
    'openai:gpt-4o-mini',
    result_type=RiskAssessment,
    system_prompt="""You are the Risk Guardian. Given a stock price and current 
    market volatility, calculate a conservative stop-loss (usually 5-10% below current) 
    and advise on the max portfolio % to risk."""
)

async def get_risk_gaudrails(ticker: str, current_price: float):
    # This simulates checking market 'VIX' or historical volatility
    prompt=f"Stock:{ticker}, Current Price: {current_price}. Calculate risk."
    result=await risk_gaurdian.run(prompt)
    return result.data