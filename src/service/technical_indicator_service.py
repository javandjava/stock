import logging
import pandas as pd
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from sqlalchemy.orm import Session

from src.repositories.repository_manager import RepositoryManager
from src.db.database import get_db
from src.technical_analyzer import TechnicalAnalyzer

logger = logging.getLogger(__name__)


class TechnicalIndicatorService:
    """
    股票技术指标计算服务类
    负责计算股票的各项技术指标
    """
    
    def __init__(self, db: Session = None):
        """
        初始化技术指标计算服务
        
        Args:
            db: 数据库会话，如果为None则会获取新的会话
        """
        self.db = db if db else next(get_db())
        self.repository_manager = RepositoryManager(self.db)
        self.tech_analyzer = TechnicalAnalyzer()
    
    def calculate_single_stock_technical(self, symbol: str) -> bool:
        """
        计算单只股票的技术指标
        
        Args:
            symbol: 股票代码
        
        Returns:
            bool: 是否成功计算
        """
        try:
            logger.info(f"开始计算股票 {symbol} 的技术指标")
            
            # 获取数据库中的日线数据
            try:
                # 查询该股票的所有日线数据
                daily_data = self.repository_manager.stock_daily_repository.get_by_symbol(symbol)
                
                if not daily_data:
                    logger.warning(f"股票 {symbol} 没有日线数据")
                    return False
                
                logger.info(f"获取到股票 {symbol} 的 {len(daily_data)} 条日线数据")
                
                # 转换为DataFrame格式
                df = pd.DataFrame([{
                    'trade_date': item.trade_date,
                    'open': item.open,
                    'high': item.high,
                    'low': item.low,
                    'close': item.close,
                    'volume': item.volume
                } for item in daily_data])
                
            except Exception as e:
                logger.error(f"获取股票 {symbol} 日线数据失败: {e}")
                return False
            
            # 按日期排序
            df['trade_date'] = pd.to_datetime(df['trade_date'])
            df = df.sort_values('trade_date')
            
            # 计算技术指标
            try:
                df = self.tech_analyzer.calculate_all_indicators(df)
                logger.info(f"成功计算股票 {symbol} 的技术指标")
            except Exception as e:
                logger.error(f"计算股票 {symbol} 技术指标失败: {e}")
                return False
            
            # 准备技术指标数据
            tech_data_list = self.tech_analyzer.prepare_technical_data(df)
            
            # 为每个数据项添加股票代码
            for data in tech_data_list:
                data['symbol'] = symbol
            
            # 保存到数据库
            try:
                # 批量创建或更新技术指标数据
                self.repository_manager.stock_technical_repository.batch_create_or_update(tech_data_list)
                logger.info(f"成功保存股票 {symbol} 的技术指标数据")
                return True
            except Exception as e:
                logger.error(f"保存股票 {symbol} 技术指标数据失败: {e}")
                return False
                
        except Exception as e:
            logger.error(f"计算股票 {symbol} 技术指标时出错: {str(e)}", exc_info=True)
            return False
    
    def calculate_all_stocks_technical(self, symbols: List[str] = None, max_workers: int = 10) -> Dict[str, int]:
        """
        计算多只股票的技术指标（多线程）
        
        Args:
            symbols: 股票代码列表，如果为None则计算所有股票
            max_workers: 最大工作线程数
        
        Returns:
            Dict[str, int]: 计算结果统计 {total: 总数, success: 成功数, failed: 失败数}
        """
        result = {'total': 0, 'success': 0, 'failed': 0}
        
        try:
            # 如果没有指定股票列表，则获取所有股票
            if symbols is None:
                stocks = self.repository_manager.stock_basic_repository.get_all()
                symbols = [stock.symbol for stock in stocks]
            
            result['total'] = len(symbols)
            logger.info(f"需要计算 {len(symbols)} 只股票的技术指标")
            
            # 创建线程池
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # 提交任务
                futures = {executor.submit(self.calculate_single_stock_technical, symbol): symbol for symbol in symbols}
                
                # 处理结果
                for future in as_completed(futures):
                    symbol = futures[future]
                    try:
                        if future.result():
                            result['success'] += 1
                        else:
                            result['failed'] += 1
                    except Exception as e:
                        logger.error(f"股票 {symbol} 技术指标计算失败: {str(e)}")
                        result['failed'] += 1
            
            logger.info(f"技术指标计算完成，总计: {result['total']}，成功: {result['success']}，失败: {result['failed']}")
            return result
            
        except Exception as e:
            logger.error(f"批量计算技术指标时出错: {str(e)}", exc_info=True)
            return result
    
    def get_stock_technical_data(self, symbol: str, start_date: str = None, end_date: str = None) -> Optional[pd.DataFrame]:
        """
        获取股票的技术指标数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            Optional[pd.DataFrame]: 技术指标数据的DataFrame
        """
        try:
            tech_data = self.repository_manager.stock_technical_repository.get_by_symbol_and_date_range(
                symbol, start_date, end_date
            )
            
            if not tech_data:
                logger.warning(f"没有找到股票 {symbol} 的技术指标数据")
                return None
            
            # 转换为DataFrame
            df = pd.DataFrame([{
                'trade_date': item.trade_date,
                'ma_5': item.ma_5,
                'ma_10': item.ma_10,
                'ma_20': item.ma_20,
                'ma_60': item.ma_60,
                'macd_dif': item.macd_dif,
                'macd_dea': item.macd_dea,
                'macd_histogram': item.macd_histogram,
                'kdj_k': item.kdj_k,
                'kdj_d': item.kdj_d,
                'kdj_j': item.kdj_j,
                'rsi_6': item.rsi_6,
                'rsi_12': item.rsi_12,
                'rsi_24': item.rsi_24,
                'obv': item.obv,
                'vrsi_6': item.vrsi_6,
                'vrsi_12': item.vrsi_12,
                'boll_upper': item.boll_upper,
                'boll_middle': item.boll_middle,
                'boll_lower': item.boll_lower
            } for item in tech_data])
            
            # 按日期排序
            df['trade_date'] = pd.to_datetime(df['trade_date'])
            df = df.sort_values('trade_date')
            
            return df
            
        except Exception as e:
            logger.error(f"获取股票 {symbol} 技术指标数据失败: {e}")
            return None
    
    def get_latest_technical_indicators(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        获取股票最新的技术指标
        
        Args:
            symbol: 股票代码
        
        Returns:
            Optional[Dict[str, Any]]: 最新技术指标数据
        """
        try:
            latest_tech = self.repository_manager.stock_technical_repository.get_latest(symbol)
            
            if not latest_tech:
                logger.warning(f"没有找到股票 {symbol} 的最新技术指标数据")
                return None
            
            return {
                'trade_date': latest_tech.trade_date,
                'ma_5': latest_tech.ma_5,
                'ma_10': latest_tech.ma_10,
                'ma_20': latest_tech.ma_20,
                'ma_60': latest_tech.ma_60,
                'macd_dif': latest_tech.macd_dif,
                'macd_dea': latest_tech.macd_dea,
                'macd_histogram': latest_tech.macd_histogram,
                'kdj_k': latest_tech.kdj_k,
                'kdj_d': latest_tech.kdj_d,
                'kdj_j': latest_tech.kdj_j,
                'rsi_6': latest_tech.rsi_6,
                'rsi_12': latest_tech.rsi_12,
                'rsi_24': latest_tech.rsi_24,
                'obv': latest_tech.obv,
                'vrsi_6': latest_tech.vrsi_6,
                'vrsi_12': latest_tech.vrsi_12,
                'boll_upper': latest_tech.boll_upper,
                'boll_middle': latest_tech.boll_middle,
                'boll_lower': latest_tech.boll_lower
            }
            
        except Exception as e:
            logger.error(f"获取股票 {symbol} 最新技术指标失败: {e}")
            return None
    
    def close(self):
        """
        关闭数据库会话
        """
        if self.db:
            self.db.close()
            self.db = None