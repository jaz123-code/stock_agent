from pydantic_ai import Agent
from dotenv import load_dotenv
from market_api.simulator import simulate_market_shock
from agent.main import orchestrator


load_dotenv()

strategist_agent=Agent(
    'openai:gpt-4o',
    system_prompt="""You are the Scenario Strategist. Your job is to take 
    simulated price data and explain the 'Worst Case Scenario' to the user. 
    Be direct, clinical, and focused on capital preservation."""

)

@orchestrator.tool
async def run_stress_test(ticker: str, price: float):
    # Simulate a -10% "Agentic Tech Selloff" (common in 2026)
    shock_data=await simulate_market_shock(ticker, price, -0.10)

    res=await strategist_agent.run(
        f"If the market drops 10%, {ticker} is modeled to hit {shock_data['simulated_price']}. "
        "What is our defensive strategy?"
    )
    return res.data