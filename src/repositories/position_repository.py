# position_repository.py
from typing import List, Optional
from sqlalchemy.orm import Session
from models.position import Position
import logging

logger = logging.getLogger(__name__)

class PositionRepository:
    """持仓数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol(self, symbol: str) -> Optional[Position]:
        """根据股票代码获取持仓
        
        Args:
            symbol: 股票代码
            
        Returns:
            Position对象或None
        """
        try:
            return self.session.query(Position).filter_by(symbol=symbol).first()
        except Exception as e:
            logger.error(f"获取持仓 {symbol} 失败: {e}")
            return None
    
    def get_all(self) -> List[Position]:
        """获取所有持仓
        
        Returns:
            Position对象列表
        """
        try:
            return self.session.query(Position).all()
        except Exception as e:
            logger.error(f"获取所有持仓失败: {e}")
            return []
    
    def create_or_update(self, position: Position) -> Position:
        """创建或更新持仓
        
        Args:
            position: Position对象
            
        Returns:
            创建或更新后的Position对象
        """
        try:
            existing = self.get_by_symbol(position.symbol)
            
            if existing:
                # 更新现有持仓
                for key, value in position.__dict__.items():
                    if key != '_sa_instance_state' and value is not None:
                        setattr(existing, key, value)
                self.session.commit()
                self.session.refresh(existing)
                return existing
            else:
                # 创建新持仓
                self.session.add(position)
                self.session.commit()
                self.session.refresh(position)
                return position
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建或更新持仓失败: {e}")
            raise
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除持仓
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(Position).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除持仓 {symbol} 失败: {e}")
            raise
    
    def update_position(self, symbol: str, quantity: int, avg_price: float) -> Position:
        """更新持仓数量和均价
        
        Args:
            symbol: 股票代码
            quantity: 持仓数量
            avg_price: 平均价格
            
        Returns:
            更新后的Position对象
        """
        try:
            position = self.get_by_symbol(symbol)
            
            if position:
                position.quantity = quantity
                position.avg_price = avg_price
            else:
                position = Position(
                    symbol=symbol,
                    quantity=quantity,
                    avg_price=avg_price
                )
                self.session.add(position)
            
            self.session.commit()
            self.session.refresh(position)
            return position
        except Exception as e:
            self.session.rollback()
            logger.error(f"更新持仓 {symbol} 失败: {e}")
            raise
    
    def get_total_value(self, current_prices: dict) -> float:
        """计算总持仓价值
        
        Args:
            current_prices: 当前价格字典 {symbol: price}
            
        Returns:
            总持仓价值
        """
        try:
            positions = self.get_all()
            total_value = 0.0
            
            for pos in positions:
                if pos.symbol in current_prices:
                    total_value += pos.quantity * current_prices[pos.symbol]
            
            return total_value
        except Exception as e:
            logger.error(f"计算总持仓价值失败: {e}")
            return 0.0