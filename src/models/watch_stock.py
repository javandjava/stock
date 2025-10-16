# models/watch_stock.py
from sqlalchemy import Column, BigInteger, String, Date, DateTime, DECIMAL, Text,Integer
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class WatchStock(Base):
    """关注股票表"""
    __tablename__ = 'watch_stocks'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    add_date = Column(Date, nullable=False, comment='加入关注日期')
    add_reason = Column(Text, comment='关注原因')
    confidence_score = Column(DECIMAL(5, 2), comment='置信度分数')
    status = Column(Integer, default=1, comment='状态:1关注 0取消')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')

    def __repr__(self):
        return f"<WatchStock(symbol='{self.symbol}', confidence_score={self.confidence_score}, status={self.status})>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'add_date': self.add_date.isoformat() if self.add_date else None,
            'add_reason': self.add_reason,
            'confidence_score': float(self.confidence_score) if self.confidence_score else None,
            'status': self.status,
            'created_time': self.created_time.isoformat() if self.created_time else None
        }