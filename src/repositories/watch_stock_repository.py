# watch_stock_repository.py
from typing import List, Optional
from sqlalchemy.orm import Session
from models.watch_stock import WatchStock
import logging

logger = logging.getLogger(__name__)

class WatchStockRepository:
    """关注股票数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol(self, symbol: str) -> Optional[WatchStock]:
        """根据股票代码获取关注股票
        
        Args:
            symbol: 股票代码
            
        Returns:
            WatchStock对象或None
        """
        try:
            return self.session.query(WatchStock).filter_by(symbol=symbol).first()
        except Exception as e:
            logger.error(f"获取关注股票 {symbol} 失败: {e}")
            return None
    
    def get_all(self) -> List[WatchStock]:
        """获取所有关注股票
        
        Returns:
            WatchStock对象列表
        """
        try:
            return self.session.query(WatchStock).all()
        except Exception as e:
            logger.error(f"获取所有关注股票失败: {e}")
            return []
    
    def create(self, watch_stock: WatchStock) -> WatchStock:
        """创建关注股票
        
        Args:
            watch_stock: WatchStock对象
            
        Returns:
            创建的WatchStock对象
        """
        try:
            # 检查是否已存在
            existing = self.get_by_symbol(watch_stock.symbol)
            if existing:
                logger.warning(f"股票 {watch_stock.symbol} 已在关注列表中")
                return existing
            
            self.session.add(watch_stock)
            self.session.commit()
            self.session.refresh(watch_stock)
            return watch_stock
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建关注股票失败: {e}")
            raise
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除关注股票
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(WatchStock).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除关注股票 {symbol} 失败: {e}")
            raise
    
    def exists(self, symbol: str) -> bool:
        """检查股票是否在关注列表中
        
        Args:
            symbol: 股票代码
            
        Returns:
            是否存在
        """
        try:
            return self.session.query(WatchStock).filter_by(symbol=symbol).first() is not None
        except Exception as e:
            logger.error(f"检查股票 {symbol} 是否在关注列表中失败: {e}")
            return False
    
    def get_symbols(self) -> List[str]:
        """获取所有关注股票的代码
        
        Returns:
            股票代码列表
        """
        try:
            results = self.session.query(WatchStock.symbol).all()
            return [r[0] for r in results]
        except Exception as e:
            logger.error(f"获取所有关注股票代码失败: {e}")
            return []