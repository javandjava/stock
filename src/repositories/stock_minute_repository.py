# stock_minute_repository.py
from typing import List, Optional
from datetime import datetime, date
from sqlalchemy.orm import Session
from models.stock_minute import StockMinute
import logging
import pandas as pd

logger = logging.getLogger(__name__)

class StockMinuteRepository:
    """股票分钟数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol_and_datetime(self, symbol: str, trade_datetime: datetime) -> Optional[StockMinute]:
        """根据股票代码和时间获取分钟数据
        
        Args:
            symbol: 股票代码
            trade_datetime: 交易时间
            
        Returns:
            StockMinute对象或None
        """
        try:
            return self.session.query(StockMinute).filter_by(
                symbol=symbol, 
                trade_datetime=trade_datetime
            ).first()
        except Exception as e:
            logger.error(f"获取股票 {symbol} {trade_datetime} 分钟数据失败: {e}")
            return None
    
    def get_by_symbol_and_date(self, symbol: str, trade_date: date, limit: int = None) -> List[StockMinute]:
        """获取股票指定日期的分钟数据
        
        Args:
            symbol: 股票代码
            trade_date: 交易日期
            limit: 返回数量限制
            
        Returns:
            StockMinute对象列表
        """
        try:
            # 构建日期范围
            start_datetime = datetime.combine(trade_date, datetime.min.time())
            end_datetime = datetime.combine(trade_date, datetime.max.time())
            
            query = self.session.query(StockMinute).filter(
                StockMinute.symbol == symbol,
                StockMinute.trade_datetime >= start_datetime,
                StockMinute.trade_datetime <= end_datetime
            )
            
            query = query.order_by(StockMinute.trade_datetime)
            
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except Exception as e:
            logger.error(f"获取股票 {symbol} {trade_date} 分钟数据失败: {e}")
            return []
    
    def get_by_symbol(self, symbol: str, start_datetime: datetime = None, end_datetime: datetime = None, limit: int = None) -> List[StockMinute]:
        """获取股票指定时间范围的分钟数据
        
        Args:
            symbol: 股票代码
            start_datetime: 开始时间
            end_datetime: 结束时间
            limit: 返回数量限制
            
        Returns:
            StockMinute对象列表
        """
        try:
            query = self.session.query(StockMinute).filter_by(symbol=symbol)
            
            if start_datetime:
                query = query.filter(StockMinute.trade_datetime >= start_datetime)
            if end_datetime:
                query = query.filter(StockMinute.trade_datetime <= end_datetime)
            
            query = query.order_by(StockMinute.trade_datetime)
            
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except Exception as e:
            logger.error(f"获取股票 {symbol} 分钟数据失败: {e}")
            return []
    
    def bulk_create_from_dataframe(self, df: pd.DataFrame) -> int:
        """从DataFrame批量创建分钟数据
        
        Args:
            df: 包含分钟数据的DataFrame
            
        Returns:
            创建的记录数量
        """
        try:
            if df.empty:
                return 0
            
            minute_data_list = []
            for _, row in df.iterrows():
                minute_data = StockMinute(
                    symbol=row['symbol'],
                    trade_datetime=row['trade_datetime'],
                    open=row['open'],
                    high=row['high'],
                    low=row['low'],
                    close=row['close'],
                    volume=row['volume'],
                    amount=row['amount'] if 'amount' in row else None
                )
                minute_data_list.append(minute_data)
            
            # 批量插入，每500条提交一次
            count = 0
            batch_size = 500
            
            for i in range(0, len(minute_data_list), batch_size):
                batch = minute_data_list[i:i + batch_size]
                self.session.bulk_save_objects(batch)
                count += len(batch)
            
            self.session.commit()
            return count
        except Exception as e:
            self.session.rollback()
            logger.error(f"从DataFrame批量创建分钟数据失败: {e}")
            raise
    
    def delete_by_symbol_and_date(self, symbol: str, trade_date: date) -> int:
        """删除指定股票指定日期的分钟数据
        
        Args:
            symbol: 股票代码
            trade_date: 交易日期
            
        Returns:
            删除的记录数量
        """
        try:
            # 构建日期范围
            start_datetime = datetime.combine(trade_date, datetime.min.time())
            end_datetime = datetime.combine(trade_date, datetime.max.time())
            
            result = self.session.query(StockMinute).filter(
                StockMinute.symbol == symbol,
                StockMinute.trade_datetime >= start_datetime,
                StockMinute.trade_datetime <= end_datetime
            ).delete()
            
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除股票 {symbol} {trade_date} 分钟数据失败: {e}")
            raise
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除指定股票的所有分钟数据
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(StockMinute).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除股票 {symbol} 分钟数据失败: {e}")
            raise
    
    def get_latest_datetime(self, symbol: str) -> Optional[datetime]:
        """获取股票的最新分钟数据时间
        
        Args:
            symbol: 股票代码
            
        Returns:
            最新时间或None
        """
        try:
            result = self.session.query(StockMinute.trade_datetime).filter_by(
                symbol=symbol
            ).order_by(StockMinute.trade_datetime.desc()).first()
            
            return result[0] if result else None
        except Exception as e:
            logger.error(f"获取股票 {symbol} 最新分钟数据时间失败: {e}")
            return None