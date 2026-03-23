from typing import List
from sqlalchemy import String, Integer, Boolean, Column
from sqlalchemy.orm import declarative_base
import datetime


Base=declarative_base()


class Stock(Base):
    __tablename__ = "Stocks_chat"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp: datetime
    ticker: str
    prediction_price: float
    sentiment_score: float
    actual_price_at_review: float=None
    was_correct: bool=None

        


