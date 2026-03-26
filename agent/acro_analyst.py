from pydantic_ai import Agent, RunContext
from pydantic import BaseModel
from pydantic import Field
class MacroImpact(BaseModel):
    fed_outlook: str
    inflation_risk: int= Field(ge=1, le=10)
    market_liquidity: str 
    overall_bias: str

macro_specialist=Agent(
    'openai:gpt-4o-mini',
    result_type=MacroImpact,
    system_prompt="""You are a Macro Economist. Analyze the current interest rate 
    environment and inflation data. Do not look at specific stocks; only report 
    on the 'Market Weather' for the next 30 days."""
)