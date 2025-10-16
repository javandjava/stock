# models/stock_technical.py
from sqlalchemy import Column, BigInteger, String, Date, DateTime, DECIMAL, Text
from sqlalchemy.sql import func
from db.base import Base
from datetime import datetime


class StockTechnical(Base):
    """股票技术指标表"""
    __tablename__ = 'stock_technical'

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment='主键ID')
    symbol = Column(String(20), nullable=False, index=True, comment='股票代码')
    trade_date = Column(Date, nullable=False, index=True, comment='交易日期')

    # 移动平均线
    ma_5 = Column(DECIMAL(10, 3), comment='5日均线')
    ma_10 = Column(DECIMAL(10, 3), comment='10日均线')
    ma_20 = Column(DECIMAL(10, 3), comment='20日均线')
    ma_60 = Column(DECIMAL(10, 3), comment='60日均线')

    # MACD指标
    macd_dif = Column(DECIMAL(10, 4), comment='DIF值')
    macd_dea = Column(DECIMAL(10, 4), comment='DEA值')
    macd_histogram = Column(DECIMAL(10, 4), comment='MACD柱')

    # KDJ指标
    kdj_k = Column(DECIMAL(8, 4), comment='K值')
    kdj_d = Column(DECIMAL(8, 4), comment='D值')
    kdj_j = Column(DECIMAL(8, 4), comment='J值')

    # RSI指标
    rsi_6 = Column(DECIMAL(8, 4), comment='RSI6')
    rsi_12 = Column(DECIMAL(8, 4), comment='RSI12')
    rsi_24 = Column(DECIMAL(8, 4), comment='RSI24')

    # OBV指标
    obv = Column(DECIMAL(15, 2), comment='OBV值')

    # VRSI指标
    vrsi_6 = Column(DECIMAL(8, 4), comment='VRSI6')
    vrsi_12 = Column(DECIMAL(8, 4), comment='VRSI12')

    # 布林带
    boll_upper = Column(DECIMAL(10, 3), comment='布林上轨')
    boll_middle = Column(DECIMAL(10, 3), comment='布林中轨')
    boll_lower = Column(DECIMAL(10, 3), comment='布林下轨')

    created_time = Column(DateTime, default=datetime.now, comment='创建时间')

    def __repr__(self):
        return f"<StockTechnical(symbol='{self.symbol}', trade_date='{self.trade_date}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'trade_date': self.trade_date.isoformat() if self.trade_date else None,
            'ma_5': float(self.ma_5) if self.ma_5 else None,
            'ma_10': float(self.ma_10) if self.ma_10 else None,
            'ma_20': float(self.ma_20) if self.ma_20 else None,
            'ma_60': float(self.ma_60) if self.ma_60 else None,
            'macd_dif': float(self.macd_dif) if self.macd_dif else None,
            'macd_dea': float(self.macd_dea) if self.macd_dea else None,
            'macd_histogram': float(self.macd_histogram) if self.macd_histogram else None,
            'kdj_k': float(self.kdj_k) if self.kdj_k else None,
            'kdj_d': float(self.kdj_d) if self.kdj_d else None,
            'kdj_j': float(self.kdj_j) if self.kdj_j else None,
            'rsi_6': float(self.rsi_6) if self.rsi_6 else None,
            'rsi_12': float(self.rsi_12) if self.rsi_12 else None,
            'rsi_24': float(self.rsi_24) if self.rsi_24 else None,
            'obv': float(self.obv) if self.obv else None,
            'vrsi_6': float(self.vrsi_6) if self.vrsi_6 else None,
            'vrsi_12': float(self.vrsi_12) if self.vrsi_12 else None,
            'boll_upper': float(self.boll_upper) if self.boll_upper else None,
            'boll_middle': float(self.boll_middle) if self.boll_middle else None,
            'boll_lower': float(self.boll_lower) if self.boll_lower else None,
            'created_time': self.created_time.isoformat() if self.created_time else None
        }