import numpy as np

async def get_technical_indicators(ticker, prices: list):
    """Calculates SMA50, SMA200 and checks for a 'Golden Cross'."""
    if not prices or len(prices) < 200:
        return {"error": "Not enough data for 200-day analysis"}
    
    price_arr = np.array(prices, dtype=float)
    sma50 = np.mean(price_arr[-50:])
    sma200 = np.mean(price_arr[-200:])

    trend="Bullish" if sma50 > sma200 else "Bearish"
    is_golden_cross = (price_arr[-1] > sma50) and (sma50 > sma200)

    return {
        "ticker": ticker,
        "sma50": round(sma50, 2),
        "sma200": round(sma200, 2),
        "trend": trend,
        "is_golden_cross": "GOLDEN CROSS" if  is_golden_cross else "Neutral"
    }