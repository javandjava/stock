# stock_technical_repository.py
from typing import List, Optional
from datetime import date
from sqlalchemy.orm import Session
from models.stock_technical import StockTechnical
import logging
import pandas as pd

logger = logging.getLogger(__name__)

class StockTechnicalRepository:
    """股票技术指标数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库
        
        Args:
            session: 数据库会话
        """
        self.session = session
    
    def get_by_symbol_and_date(self, symbol: str, trade_date: date) -> Optional[StockTechnical]:
        """根据股票代码和日期获取技术指标
        
        Args:
            symbol: 股票代码
            trade_date: 交易日期
            
        Returns:
            StockTechnical对象或None
        """
        try:
            return self.session.query(StockTechnical).filter_by(
                symbol=symbol, 
                trade_date=trade_date
            ).first()
        except Exception as e:
            logger.error(f"获取股票 {symbol} {trade_date} 技术指标失败: {e}")
            return None
    
    def get_by_symbol(self, symbol: str, start_date: date = None, end_date: date = None, limit: int = None) -> List[StockTechnical]:
        """获取股票指定日期范围的技术指标
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回数量限制
            
        Returns:
            StockTechnical对象列表
        """
        try:
            query = self.session.query(StockTechnical).filter_by(symbol=symbol)
            
            if start_date:
                query = query.filter(StockTechnical.trade_date >= start_date)
            if end_date:
                query = query.filter(StockTechnical.trade_date <= end_date)
            
            query = query.order_by(StockTechnical.trade_date.desc())
            
            if limit:
                query = query.limit(limit)
            
            # 返回时按日期升序
            results = query.all()
            results.reverse()
            return results
        except Exception as e:
            logger.error(f"获取股票 {symbol} 技术指标失败: {e}")
            return []
    
    def create_or_update(self, technical: StockTechnical) -> StockTechnical:
        """创建或更新技术指标
        
        Args:
            technical: StockTechnical对象
            
        Returns:
            创建或更新后的StockTechnical对象
        """
        try:
            existing = self.get_by_symbol_and_date(technical.symbol, technical.trade_date)
            
            if existing:
                # 更新现有记录
                for key, value in technical.__dict__.items():
                    if key != '_sa_instance_state' and value is not None:
                        setattr(existing, key, value)
                self.session.commit()
                self.session.refresh(existing)
                return existing
            else:
                # 创建新记录
                self.session.add(technical)
                self.session.commit()
                self.session.refresh(technical)
                return technical
        except Exception as e:
            self.session.rollback()
            logger.error(f"创建或更新技术指标失败: {e}")
            raise
    
    def bulk_create_or_update_from_dataframe(self, df: pd.DataFrame) -> int:
        """从DataFrame批量创建或更新技术指标
        
        Args:
            df: 包含技术指标的DataFrame
            
        Returns:
            处理的记录数量
        """
        try:
            if df.empty:
                return 0
            
            count = 0
            for _, row in df.iterrows():
                # 准备技术指标数据
                technical_data = {
                    'symbol': row['symbol'],
                    'trade_date': row['trade_date']
                }
                
                # 添加MA指标
                for period in [5, 10, 20, 60]:
                    if f'ma_{period}' in row:
                        technical_data[f'ma_{period}'] = row[f'ma_{period}']
                
                # 添加MACD指标
                if 'macd_dif' in row:
                    technical_data['macd_dif'] = row['macd_dif']
                if 'macd_dea' in row:
                    technical_data['macd_dea'] = row['macd_dea']
                if 'macd_histogram' in row:
                    technical_data['macd_histogram'] = row['macd_histogram']
                
                # 添加KDJ指标
                if 'kdj_k' in row:
                    technical_data['kdj_k'] = row['kdj_k']
                if 'kdj_d' in row:
                    technical_data['kdj_d'] = row['kdj_d']
                if 'kdj_j' in row:
                    technical_data['kdj_j'] = row['kdj_j']
                
                # 添加RSI指标
                for period in [6, 12, 24]:
                    if f'rsi_{period}' in row:
                        technical_data[f'rsi_{period}'] = row[f'rsi_{period}']
                
                # 添加OBV指标
                if 'obv' in row:
                    technical_data['obv'] = row['obv']
                
                # 添加VRSI指标
                for period in [6, 12]:
                    if f'vrsi_{period}' in row:
                        technical_data[f'vrsi_{period}'] = row[f'vrsi_{period}']
                
                # 添加布林带指标
                if 'boll_upper' in row:
                    technical_data['boll_upper'] = row['boll_upper']
                if 'boll_middle' in row:
                    technical_data['boll_middle'] = row['boll_middle']
                if 'boll_lower' in row:
                    technical_data['boll_lower'] = row['boll_lower']
                
                # 创建或更新
                technical = StockTechnical(**technical_data)
                self.create_or_update(technical)
                count += 1
                
                # 每50条提交一次
                if count % 50 == 0:
                    self.session.flush()
            
            self.session.commit()
            return count
        except Exception as e:
            self.session.rollback()
            logger.error(f"从DataFrame批量创建或更新技术指标失败: {e}")
            raise
    
    def delete_by_symbol(self, symbol: str) -> int:
        """删除指定股票的所有技术指标
        
        Args:
            symbol: 股票代码
            
        Returns:
            删除的记录数量
        """
        try:
            result = self.session.query(StockTechnical).filter_by(symbol=symbol).delete()
            self.session.commit()
            return result
        except Exception as e:
            self.session.rollback()
            logger.error(f"删除股票 {symbol} 技术指标失败: {e}")
            raise
    
    def get_latest_indicators(self, symbol: str) -> Optional[StockTechnical]:
        """获取股票最新的技术指标
        
        Args:
            symbol: 股票代码
            
        Returns:
            最新的StockTechnical对象或None
        """
        try:
            return self.session.query(StockTechnical).filter_by(
                symbol=symbol
            ).order_by(StockTechnical.trade_date.desc()).first()
        except Exception as e:
            logger.error(f"获取股票 {symbol} 最新技术指标失败: {e}")
            return None