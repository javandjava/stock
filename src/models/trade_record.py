# models/trade_record.py
from sqlalchemy import Column, BigInteger, String, DateTime, DECIMAL, Integer, Text
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class TradeRecord(Base):
    """交易记录表"""
    __tablename__ = 'trade_records'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    trade_type = Column(Integer, nullable=False, comment='交易类型:1建仓 2加仓 3减仓 4平仓')
    trade_time = Column(DateTime, nullable=False, index=True, comment='交易时间')
    price = Column(DECIMAL(10, 3), nullable=False, comment='交易价格')
    quantity = Column(Integer, nullable=False, comment='交易数量')
    amount = Column(DECIMAL(15, 2), nullable=False, comment='交易金额')
    fee = Column(DECIMAL(10, 2), comment='手续费')
    reason = Column(Text, comment='交易原因')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')

    def __repr__(self):
        return f"<TradeRecord(symbol='{self.symbol}', trade_type={self.trade_type}, quantity={self.quantity})>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'trade_type': self.trade_type,
            'trade_time': self.trade_time.isoformat() if self.trade_time else None,
            'price': float(self.price) if self.price else None,
            'quantity': self.quantity,
            'amount': float(self.amount) if self.amount else None,
            'fee': float(self.fee) if self.fee else None,
            'reason': self.reason,
            'created_time': self.created_time.isoformat() if self.created_time else None
        }