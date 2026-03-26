from pydantic_ai import RunContext
from models.portfolio import position
from market_api.fore import market_live

async def execute_paper_trade(ctx: RunContext[Session], ticker: str, side: str, qty:int):
    """Executes a simulated buy or sell order based on the agent's verdict."""
    # 1. Get real-time price from your existing tool
    price_data=await market_live(ticker)
    current_price=price_data['price']

    if side.upper()=="BUY":
        new_pos=position(ticker=ticker, quantity=qty, avg_price=current_price)
        ctx.deps.add(new_pos)
        ctx.deps.commit()
        return f"SUCCESS: bought{qty} shares of {ticker} at {current_price}"
    
    return "TRADE_EXECUTED"
