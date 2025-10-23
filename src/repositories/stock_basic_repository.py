# stock_basic_repository.py
from typing import List, Optional
from sqlalchemy.orm import Session
from models.stock_basic import StockBasic
import logging

logger = logging.getLogger(__name__)

class StockBasicRepository:
    """股票基本信息数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol(self, symbol: str) -> Optional[StockBasic]:
        """根据股票代码获取股票信息
        
        Args:
            symbol: 股票代码
            
        Returns:
            StockBasic对象或None
        """
        try:
            return self.session.query(StockBasic).filter_by(symbol=symbol).first()
        except Exception as e:
            logger.error(f"根据股票代码 {symbol} 获取股票信息失败: {e}")
            return None
    
    def get_all(self, limit: int = None, offset: int = 0) -> List[StockBasic]:
        """获取所有股票信息
        
        Args:
            limit: 返回数量限制
            offset: 偏移量
            
        Returns:
            StockBasic对象列表
        """
        try:
            query = self.session.query(StockBasic)
            if limit:
                query = query.limit(limit)
            return query.offset(offset).all()
        except Exception as e:
            logger.error(f"获取所有股票信息失败: {e}")
            return []
    
    def create(self, stock: StockBasic) -> StockBasic:
        """创建股票信息
        
        Args:
            stock: StockBasic对象
            
        Returns:
            创建的StockBasic对象
        """
        try:
            self.session.add(stock)
            self.session.commit()
            self.session.refresh(stock)
            return stock
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建股票信息失败: {e}")
            raise
    
    def update(self, stock: StockBasic) -> StockBasic:
        """更新股票信息
        
        Args:
            stock: StockBasic对象
            
        Returns:
            更新后的StockBasic对象
        """
        try:
            self.session.commit()
            self.session.refresh(stock)
            return stock
        except Exception as e:
            self.session.rollback()
            logger.error(f"更新股票信息失败: {e}")
            raise
    
    def bulk_create_or_update(self, stocks: List[dict]) -> int:
        """批量创建或更新股票信息
        
        Args:
            stocks: 股票信息字典列表
            
        Returns:
            处理的股票数量
        """
        try:
            count = 0
            for stock_data in stocks:
                existing = self.get_by_symbol(stock_data['symbol'])
                if existing:
                    existing.name = stock_data['name']
                    existing.exchange = stock_data['exchange']
                else:
                    new_stock = StockBasic(**stock_data)
                    self.session.add(new_stock)
                count += 1
                
                # 每100条提交一次
                if count % 100 == 0:
                    self.session.commit()
            
            # 提交剩余的
            self.session.commit()
            return count
        except Exception as e:
            self.session.rollback()
            logger.error(f"批量创建或更新股票信息失败: {e}")
            raise
    
    def count(self) -> int:
        """获取股票总数
        
        Returns:
            股票数量
        """
        try:
            return self.session.query(StockBasic).count()
        except Exception as e:
            logger.error(f"获取股票总数失败: {e}")
            return 0