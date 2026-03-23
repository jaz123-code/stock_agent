async def simulate_market_shock(ticker: str, current_price: float, shock_precent: float=-0.05):
    """
    Simulates a market-wide 'shock' (e.g., -5% Nasdaq drop).
    Uses a simplified Beta of 1.5 for tech stocks as a default.
    """
    beta=1.5
    simulatede_drop=shock_precent*beta
    target_price=current_price*(1+simulatede_drop)

    return {
        "scenario": f"{abs(shock_precent*100)}% Market Correction",
        "simulated_price": round(target_price,2),
        "imapct_severity": "High" if simulatede_drop < -0.07 else "Moderate"
    }