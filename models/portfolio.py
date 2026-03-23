from sqlalchemy import Column, String, Float, Integer
from models.chat import Base

class portfolio(Base):
    __tablename__="portfolio_holdings"

    id=Column(Integer, primary_key=True)
    ticker=Column(Integer, unique=True)
    shares=Column(Integer, default=0)
    average_buy_price=Column(Float)

    