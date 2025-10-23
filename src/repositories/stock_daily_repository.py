# stock_daily_repository.py
from typing import List, Optional
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.stock_daily import StockDaily
import logging
import pandas as pd

logger = logging.getLogger(__name__)

class StockDailyRepository:
    """股票日线数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol_and_date(self, symbol: str, trade_date: date) -> Optional[StockDaily]:
        """根据股票代码和日期获取日线数据
        
        Args:
            symbol: 股票代码
            trade_date: 交易日期
            
        Returns:
            StockDaily对象或None
        """
        try:
            return self.session.query(StockDaily).filter_by(
                symbol=symbol, 
                trade_date=trade_date
            ).first()
        except Exception as e:
            logger.error(f"获取股票 {symbol} {trade_date} 日线数据失败: {e}")
            return None
    
    def get_by_symbol(self, symbol: str, start_date: date = None, end_date: date = None, limit: int = None) -> List[StockDaily]:
        """获取股票指定日期范围的日线数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回数量限制
            
        Returns:
            StockDaily对象列表
        """
        try:
            query = self.session.query(StockDaily).filter_by(symbol=symbol)
            
            if start_date:
                query = query.filter(StockDaily.trade_date >= start_date)
            if end_date:
                query = query.filter(StockDaily.trade_date <= end_date)
            
            query = query.order_by(StockDaily.trade_date.desc())
            
            if limit:
                query = query.limit(limit)
            
            # 返回时按日期升序
            results = query.all()
            results.reverse()
            return results
        except Exception as e:
            logger.error(f"获取股票 {symbol} 日线数据失败: {e}")
            return []
    
    def get_latest_date(self, symbol: str) -> Optional[date]:
        """获取股票的最新交易日期
        
        Args:
            symbol: 股票代码
            
        Returns:
            最新交易日期或None
        """
        try:
            result = self.session.query(func.max(StockDaily.trade_date)).filter_by(symbol=symbol).scalar()
            return result
        except Exception as e:
            logger.error(f"获取股票 {symbol} 最新交易日期失败: {e}")
            return None
    
    def bulk_create(self, daily_data_list: List[StockDaily]) -> int:
        """批量创建日线数据
        
        Args:
            daily_data_list: StockDaily对象列表
            
        Returns:
            创建的记录数量
        """
        try:
            if not daily_data_list:
                return 0
            
            self.session.bulk_save_objects(daily_data_list)
            self.session.commit()
            return len(daily_data_list)
        except Exception as e:
            self.session.rollback()
            logger.error(f"批量创建日线数据失败: {e}")
            raise
    
    def bulk_create_from_dataframe(self, df: pd.DataFrame) -> int:
        """从DataFrame批量创建日线数据
        
        Args:
            df: 包含日线数据的DataFrame
            
        Returns:
            创建的记录数量
        """
        try:
            if df.empty:
                return 0
            
            daily_data_list = []
            for _, row in df.iterrows():
                daily_data = StockDaily(
                    symbol=row['symbol'],
                    trade_date=row['trade_date'],
                    open=row['open'],
                    high=row['high'],
                    low=row['low'],
                    close=row['close'],
                    volume=row['volume'],
                    amount=row['amount'] if 'amount' in row else None,
                    turnover_rate=row['turnover_rate'] if 'turnover_rate' in row else None,
                    adjust_flag=row['adjust_flag']
                )
                daily_data_list.append(daily_data)
            
            return self.bulk_create(daily_data_list)
        except Exception as e:
            logger.error(f"从DataFrame批量创建日线数据失败: {e}")
            raise
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除指定股票的所有日线数据
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(StockDaily).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除股票 {symbol} 日线数据失败: {e}")
            raise
    
    def count_by_symbol(self, symbol: str) -> int:
        """获取指定股票的日线数据条数
        
        Args:
            symbol: 股票代码
            
        Returns:
            记录数量
        """
        try:
            return self.session.query(StockDaily).filter_by(symbol=symbol).count()
        except Exception as e:
            logger.error(f"统计股票 {symbol} 日线数据条数失败: {e}")
            return 0