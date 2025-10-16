# models/position.py
from sqlalchemy import Column, BigInteger, String, Date, DateTime, DECIMAL, Integer
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class Position(Base):
    """持仓表"""
    __tablename__ = 'positions'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    buy_date = Column(Date, nullable=False, comment='买入日期')
    buy_price = Column(DECIMAL(10, 3), nullable=False, comment='买入价格')
    current_price = Column(DECIMAL(10, 3), comment='当前价格')
    quantity = Column(Integer, nullable=False, comment='持仓数量')
    total_cost = Column(DECIMAL(15, 2), nullable=False, comment='总成本')
    current_value = Column(DECIMAL(15, 2), comment='当前市值')
    profit_loss = Column(DECIMAL(15, 2), comment='盈亏金额')
    profit_loss_rate = Column(DECIMAL(8, 4), comment='盈亏比例')
    status = Column(Integer, default=1, comment='状态:1持仓 0平仓')
    created_time = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def __repr__(self):
        return f"<Position(symbol='{self.symbol}', quantity={self.quantity}, profit_loss={self.profit_loss})>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'buy_date': self.buy_date.isoformat() if self.buy_date else None,
            'buy_price': float(self.buy_price) if self.buy_price else None,
            'current_price': float(self.current_price) if self.current_price else None,
            'quantity': self.quantity,
            'total_cost': float(self.total_cost) if self.total_cost else None,
            'current_value': float(self.current_value) if self.current_value else None,
            'profit_loss': float(self.profit_loss) if self.profit_loss else None,
            'profit_loss_rate': float(self.profit_loss_rate) if self.profit_loss_rate else None,
            'status': self.status,
            'created_time': self.created_time.isoformat() if self.created_time else None,
            'updated_time': self.updated_time.isoformat() if self.updated_time else None
        }