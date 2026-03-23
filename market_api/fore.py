from twelvedata import TDClient
from dotenv import load_dotenv
import os

from pydantic import BaseModel
import json
import websocket
from typing import List



class Market(BaseModel):
    market: str

class NewsRequest(BaseModel):
    symbols: List[str]
class NewsResponse(BaseModel):
     messages: List[str]

load_dotenv()
td=TDClient(apikey=os.getenv("TWELVEDATA_API_KEY"))
Finnhub_Api_key=os.getenv("FINNHUB_API_KEY")

async def market_live(market: str):
    try:
        price=td.price(
            symbol=market
        ).as_json()
        return {
            "market-name": market,
            "price": price
        }
    except Exception as e:
        return {
            "error": str(e)
        }

async def finnhub_news_stream(request: NewsRequest)-> NewsResponse:
    """Connects to Finnhub websocket and fetches news for given stock symbols."""
    messages=[]
    
    def on_message(ws, message):
        messages.append(message)
        ws.close() # Close after receiving first batch for tool response
    
    def on_error(ws, error):
        messages.append(str(error))
    
    def on_open(ws):
        for symbol in request.symbols:
            ws.send(json.dumps({"type": "subscribe", "symbol": symbol}))

    ws = websocket.WebSocketApp(
        f"wss://ws.finnhub.io?token={Finnhub_Api_key}",
        on_message=on_message,
        on_error=on_error,
        on_open=on_open
    )
    
    # Run with a timeout so the agent doesn't hang forever
    ws.run_forever(timeout=5)
    return NewsResponse(messages=messages)


async def finnhub_press_conferences(request: NewsRequest)-> NewsResponse:
    """Connects to Finnhub websocket and fetches trade/pr data for given stock symbols."""
    messages=[]
    
    def on_message(ws, message):
        messages.append(message)
        ws.close()

    def on_error(ws, error):
        messages.append(str(error))

    def on_open(ws):
        for symbol in request.symbols:
            ws.send(json.dumps({"type": "subscribe", "symbol": symbol}))

    ws = websocket.WebSocketApp(
        f"wss://ws.finnhub.io?token={Finnhub_Api_key}",
        on_message=on_message,
        on_error=on_error,
        on_open=on_open
    )
    ws.run_forever(timeout=5)
    return NewsResponse(messages=messages)