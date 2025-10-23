# trade_record_repository.py
from typing import List, Optional
from datetime import datetime, date
from sqlalchemy.orm import Session
from models.trade_record import TradeRecord
import logging

logger = logging.getLogger(__name__)

class TradeRecordRepository:
    """交易记录数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_id(self, record_id: int) -> Optional[TradeRecord]:
        """根据ID获取交易记录
        
        Args:
            record_id: 记录ID
            
        Returns:
            TradeRecord对象或None
        """
        try:
            return self.session.query(TradeRecord).filter_by(id=record_id).first()
        except Exception as e:
            logger.error(f"获取交易记录 {record_id} 失败: {e}")
            return None
    
    def get_by_symbol(self, symbol: str, start_date: date = None, end_date: date = None, limit: int = None) -> List[TradeRecord]:
        """获取指定股票的交易记录
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回数量限制
            
        Returns:
            TradeRecord对象列表
        """
        try:
            query = self.session.query(TradeRecord).filter_by(symbol=symbol)
            
            if start_date:
                query = query.filter(TradeRecord.trade_date >= start_date)
            if end_date:
                query = query.filter(TradeRecord.trade_date <= end_date)
            
            query = query.order_by(TradeRecord.trade_date.desc(), TradeRecord.id.desc())
            
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except Exception as e:
            logger.error(f"获取股票 {symbol} 交易记录失败: {e}")
            return []
    
    def get_all(self, start_date: date = None, end_date: date = None, limit: int = None) -> List[TradeRecord]:
        """获取所有交易记录
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回数量限制
            
        Returns:
            TradeRecord对象列表
        """
        try:
            query = self.session.query(TradeRecord)
            
            if start_date:
                query = query.filter(TradeRecord.trade_date >= start_date)
            if end_date:
                query = query.filter(TradeRecord.trade_date <= end_date)
            
            query = query.order_by(TradeRecord.trade_date.desc(), TradeRecord.id.desc())
            
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except Exception as e:
            logger.error(f"获取所有交易记录失败: {e}")
            return []
    
    def create(self, trade_record: TradeRecord) -> TradeRecord:
        """创建交易记录
        
        Args:
            trade_record: TradeRecord对象
            
        Returns:
            创建的TradeRecord对象
        """
        try:
            self.session.add(trade_record)
            self.session.commit()
            self.session.refresh(trade_record)
            return trade_record
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建交易记录失败: {e}")
            raise
    
    def bulk_create(self, trade_records: List[TradeRecord]) -> int:
        """批量创建交易记录
        
        Args:
            trade_records: TradeRecord对象列表
            
        Returns:
            创建的记录数量
        """
        try:
            if not trade_records:
                return 0
            
            self.session.bulk_save_objects(trade_records)
            self.session.commit()
            return len(trade_records)
        except Exception as e:
            self.session.rollback()
            logger.error(f"批量创建交易记录失败: {e}")
            raise
    
    def delete_by_id(self, record_id: int) -> int:
        """删除交易记录
        
        Args:
            record_id: 记录ID
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(TradeRecord).filter_by(id=record_id).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除交易记录 {record_id} 失败: {e}")
            raise
    
    def get_trade_summary(self, symbol: str, start_date: date = None, end_date: date = None) -> dict:
        """获取交易汇总信息
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            汇总信息字典
        """
        try:
            query = self.session.query(TradeRecord).filter_by(symbol=symbol)
            
            if start_date:
                query = query.filter(TradeRecord.trade_date >= start_date)
            if end_date:
                query = query.filter(TradeRecord.trade_date <= end_date)
            
            records = query.all()
            
            summary = {
                'total_buy_quantity': 0,
                'total_sell_quantity': 0,
                'total_buy_amount': 0.0,
                'total_sell_amount': 0.0,
                'trade_count': len(records)
            }
            
            for record in records:
                if record.trade_type == 'BUY':
                    summary['total_buy_quantity'] += record.quantity
                    summary['total_buy_amount'] += record.amount
                elif record.trade_type == 'SELL':
                    summary['total_sell_quantity'] += record.quantity
                    summary['total_sell_amount'] += record.amount
            
            return summary
        except Exception as e:
            logger.error(f"获取股票 {symbol} 交易汇总失败: {e}")
            return {
                'total_buy_quantity': 0,
                'total_sell_quantity': 0,
                'total_buy_amount': 0.0,
                'total_sell_amount': 0.0,
                'trade_count': 0
            }