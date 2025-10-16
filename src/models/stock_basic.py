# models/stock_basic.py
from sqlalchemy import Column, Integer, String, Date, DateTime
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class StockBasic(Base):
    """股票基本信息表"""
    __tablename__ = 'stock_basic'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, unique=True, index=True, comment='股票代码')
    name = Column(String(100), nullable=False, comment='股票名称')
    exchange = Column(String(10), nullable=False, comment='交易所(SH/SZ)')
    industry = Column(String(100), comment='行业')
    list_date = Column(Date, comment='上市日期')
    status = Column(Integer, default=1, comment='状态:1正常 0退市')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def __repr__(self):
        return f"<StockBasic(symbol='{self.symbol}', name='{self.name}', exchange='{self.exchange}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'name': self.name,
            'exchange': self.exchange,
            'industry': self.industry,
            'list_date': self.list_date.isoformat() if self.list_date else None,
            'status': self.status,
            'created_time': self.created_time.isoformat() if self.created_time else None,
            'updated_time': self.updated_time.isoformat() if self.updated_time else None
        }