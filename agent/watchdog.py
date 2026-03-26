import asyncio
from agent.main import stream_debate_and_record
from models.chat import Stock
from sqlalchemy.orm import Session

async def monitor_watchlist(db:Session, watchlist: list):
    """
    Background task that checks for 'Sentiment Drift'.
    """
    while True:
        for ticker in watchlist:
            print(f"watchdog : checking {ticker}...")
            # 1. Run a quick sentiment check (shorter than a full debate)

            new_verdict=await stream_debate_and_record(ticker, db)

            # 2. Compare with the LAST recorded risk score in SQL
            last_record=db.query(Stock).filter(Stock.ticker==ticker).order_by(Stock.timestamp.desc()).first()

            if last_record and abs(new_verdict.risk_score-last_record.sentiment_score)>=3:
                print(f"⚠️ ALERT: {ticker} risk moved from {last_record.sentiment_score} to {new_verdict.risk_score}")
            
            await asyncio.sleep(3600)

