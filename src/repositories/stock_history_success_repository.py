# stock_history_success_repository.py
from typing import List, Optional
from datetime import date
from sqlalchemy.orm import Session
from models.stock_history_success import StockHistorySuccess
import logging

logger = logging.getLogger(__name__)

class StockHistorySuccessRepository:
    """股票历史数据获取成功记录数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol(self, symbol: str) -> Optional[StockHistorySuccess]:
        """根据股票代码获取成功记录
        
        Args:
            symbol: 股票代码
            
        Returns:
            StockHistorySuccess对象或None
        """
        try:
            return self.session.query(StockHistorySuccess).filter_by(symbol=symbol).first()
        except Exception as e:
            logger.error(f"获取股票 {symbol} 历史数据成功记录失败: {e}")
            return None
    
    def create_or_update(self, symbol: str, last_success_date: date) -> StockHistorySuccess:
        """创建或更新成功记录
        
        Args:
            symbol: 股票代码
            last_success_date: 最后成功获取的日期
            
        Returns:
            创建或更新后的StockHistorySuccess对象
        """
        try:
            existing = self.get_by_symbol(symbol)
            
            if existing:
                # 更新现有记录
                existing.last_success_date = last_success_date
                self.session.commit()
                self.session.refresh(existing)
                return existing
            else:
                # 创建新记录
                success_record = StockHistorySuccess(
                    symbol=symbol,
                    last_success_date=last_success_date
                )
                self.session.add(success_record)
                self.session.commit()
                self.session.refresh(success_record)
                return success_record
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建或更新股票历史数据成功记录失败: {e}")
            raise
    
    def get_all(self, limit: int = None, offset: int = 0) -> List[StockHistorySuccess]:
        """获取所有成功记录
        
        Args:
            limit: 返回数量限制
            offset: 偏移量
            
        Returns:
            StockHistorySuccess对象列表
        """
        try:
            query = self.session.query(StockHistorySuccess)
            if limit:
                query = query.limit(limit)
            return query.offset(offset).all()
        except Exception as e:
            logger.error(f"获取所有股票历史数据成功记录失败: {e}")
            return []
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除指定股票的成功记录
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(StockHistorySuccess).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除股票 {symbol} 历史数据成功记录失败: {e}")
            raise
    
    def count(self) -> int:
        """获取成功记录总数
        
        Returns:
            记录数量
        """
        try:
            return self.session.query(StockHistorySuccess).count()
        except Exception as e:
            logger.error(f"获取股票历史数据成功记录总数失败: {e}")
            return 0