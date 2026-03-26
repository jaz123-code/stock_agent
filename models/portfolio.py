from sqlalchemy import Column, String, Float, Integer, DateTime
from models.chat import Base
import datetime
class position(Base):
    __tablename__="paper_positions"

    id=Column(Integer, primary_key=True)
    ticker=Column(String)
    quantity=Column(Integer)
    avg_price=Column(Float)
    opened_at=Column(DateTime, default=datetime.datetime.now)
    status=Column(String, default="OPEN")

    

