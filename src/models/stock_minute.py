# models/stock_minute.py
from sqlalchemy import Column, BigInteger, String, DateTime, DECIMAL
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class StockMinute(Base):
    """股票分钟数据表"""
    __tablename__ = 'stock_minute'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    trade_time = Column(DateTime, nullable=False, index=True, comment='交易时间')
    period = Column(String(10), nullable=False, comment='周期:1,5,15,30,60分钟')
    open = Column(DECIMAL(10, 3), comment='开盘价')
    high = Column(DECIMAL(10, 3), comment='最高价')
    low = Column(DECIMAL(10, 3), comment='最低价')
    close = Column(DECIMAL(10, 3), comment='收盘价')
    volume = Column(BigInteger, comment='成交量')
    amount = Column(DECIMAL(15, 2), comment='成交额')
    adjust_flag = Column(String(10), default='qfq', comment='复权类型')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')

    def __repr__(self):
        return f"<StockMinute(symbol='{self.symbol}', trade_time='{self.trade_time}', period='{self.period}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'trade_time': self.trade_time.isoformat() if self.trade_time else None,
            'period': self.period,
            'open': float(self.open) if self.open else None,
            'high': float(self.high) if self.high else None,
            'low': float(self.low) if self.low else None,
            'close': float(self.close) if self.close else None,
            'volume': self.volume,
            'amount': float(self.amount) if self.amount else None,
            'adjust_flag': self.adjust_flag,
            'created_time': self.created_time.isoformat() if self.created_time else None
        }