from sqlalchemy import Column, Integer, String, DateTime
from db.base import Base
from datetime import datetime

class StockHistorySuccess(Base):
    __tablename__ = "stock_history_success"

    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), unique=True)
    last_update_time = Column(DateTime, default=datetime.now)
    start_date = Column(DateTime)
    end_date = Column(DateTime)

    def __repr__(self):
        return f"<StockHistorySuccess(symbol='{self.symbol}', last_update_time='{self.last_update_time}', start_date='{self.start_date}', end_date='{self.end_date}')>"