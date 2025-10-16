# models/stock_daily.py
from sqlalchemy import Column, BigInteger, String, Date, DateTime, DECIMAL
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class StockDaily(Base):
    """股票日线数据表"""
    __tablename__ = 'stock_daily'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    trade_date = Column(Date, nullable=False, index=True, comment='交易日期')
    open = Column(DECIMAL(10, 3), comment='开盘价')
    high = Column(DECIMAL(10, 3), comment='最高价')
    low = Column(DECIMAL(10, 3), comment='最低价')
    close = Column(DECIMAL(10, 3), comment='收盘价')
    volume = Column(BigInteger, comment='成交量')
    amount = Column(DECIMAL(15, 2), comment='成交额')
    turnover_rate = Column(DECIMAL(8, 4), comment='换手率')
    adjust_flag = Column(String(10), default='hfq', comment='复权类型')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')

    def __repr__(self):
        return f"<StockDaily(symbol='{self.symbol}', trade_date='{self.trade_date}', close={self.close})>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'trade_date': self.trade_date.isoformat() if self.trade_date else None,
            'open': float(self.open) if self.open else None,
            'high': float(self.high) if self.high else None,
            'low': float(self.low) if self.low else None,
            'close': float(self.close) if self.close else None,
            'volume': self.volume,
            'amount': float(self.amount) if self.amount else None,
            'turnover_rate': float(self.turnover_rate) if self.turnover_rate else None,
            'adjust_flag': self.adjust_flag,
            'created_time': self.created_time.isoformat() if self.created_time else None
        }