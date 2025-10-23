import logging
import time
import akshare as ak
import pandas as pd
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.repositories.repository_manager import RepositoryManager
from src.db.database import get_db

logger = logging.getLogger(__name__)


class StockDataService:
    """
    股票数据服务类
    负责获取股票的基本信息、历史数据等操作
    """
    
    def __init__(self, db: Session = None):
        """
        初始化股票数据服务
        
        Args:
            db: 数据库会话，如果为None则会获取新的会话
        """
        self.db = db if db else next(get_db())
        self.repository_manager = RepositoryManager(self.db)
        self.request_delay = 0.5  # 请求延迟，避免过于频繁
    
    def update_all_stocks(self) -> int:
        """
        更新所有股票的基本信息
        
        Returns:
            int: 更新的股票数量
        """
        try:
            logger.info("开始更新所有股票基本信息...")
            
            # 获取上海和深圳的股票数据
            sh_stocks = ak.stock_zh_a_basic(symbol="sh", adjust="qfq")
            sz_stocks = ak.stock_zh_a_basic(symbol="sz", adjust="qfq")
            
            # 合并数据
            all_stocks = pd.concat([sh_stocks, sz_stocks])
            
            # 准备数据
            stocks_data = []
            for _, row in all_stocks.iterrows():
                stock_data = {
                    'symbol': row['代码'],
                    'name': row['名称'],
                    'industry': row.get('所属行业', ''),
                    'market': 'sh' if row['代码'].startswith('6') else 'sz',
                    'status': 1
                }
                stocks_data.append(stock_data)
            
            # 批量创建或更新
            success_count = self.repository_manager.stock_basic_repository.batch_create_or_update(stocks_data)
            logger.info(f"成功更新 {success_count} 只股票的基本信息")
            return success_count
            
        except Exception as e:
            logger.error(f"更新股票基本信息失败: {str(e)}")
            return 0
    
    def get_stock_list(self) -> List[Dict[str, Any]]:
        """
        获取所有股票的列表
        
        Returns:
            List[Dict[str, Any]]: 股票列表
        """
        try:
            stocks = self.repository_manager.stock_basic_repository.get_all()
            return [
                {
                    'symbol': stock.symbol,
                    'name': stock.name,
                    'industry': stock.industry,
                    'market': stock.market
                }
                for stock in stocks
            ]
        except Exception as e:
            logger.error(f"获取股票列表失败: {str(e)}")
            return []
    
    def get_stock_history_data(self, symbol: str, start_date: str = None, end_date: str = None) -> Optional[pd.DataFrame]:
        """
        获取单只股票的历史数据
        
        Args:
            symbol: 股票代码
            start_date: 开始日期，格式：YYYYMMDD
            end_date: 结束日期，格式：YYYYMMDD
        
        Returns:
            Optional[pd.DataFrame]: 包含日线数据的DataFrame
        """
        adjust_flag = 'hfq'  # 使用后复权
        try:
            # 查询数据库中该股票的最大trade_date
            db_start_date = None
            try:
                max_date = self.repository_manager.stock_daily_repository.get_latest_trade_date(symbol)
                
                if max_date:
                    # 如果存在数据，设置db_start_date为最大日期+1
                    next_date = max_date + timedelta(days=1)
                    db_start_date = next_date.strftime('%Y%m%d')
                    logger.info(f"股票 {symbol} 已有数据，从 {db_start_date} 开始更新")
                else:
                    logger.info(f"股票 {symbol} 无历史数据，使用初始开始日期")
            except Exception as e:
                logger.error(f"查询股票 {symbol} 最大日期失败: {e}")
            
            # 设置最终的start_date，优先使用db_start_date
            if db_start_date:
                start_date = db_start_date
            elif start_date is None:
                # 默认获取19900101开始
                start_date = '19900101'
            
            if end_date is None:
                end_date = datetime.now().strftime('%Y%m%d')

            # 判断start_date是否接近当前日期（相差不超过2天），如果是则跳过获取数据
            current_date = datetime.now().date()
            try:
                start_date_obj = datetime.strptime(start_date, '%Y%m%d').date()
                days_diff = (current_date - start_date_obj).days
                if days_diff <= 0:  # 接近当前日期，跳过获取
                    logger.info(f"股票 {symbol} 的开始日期 {start_date} 接近当前日期，跳过获取历史数据")
                    return pd.DataFrame()
            except ValueError as e:
                logger.warning(f"日期格式转换失败: {e}")
                # 日期格式错误时继续执行，不跳过
            
            logger.info(f"获取股票 {symbol} 的日线数据，开始日期: {start_date}, 结束日期: {end_date}")

            # 使用AkShare获取日线数据，使用后复权
            stock_df = ak.stock_zh_a_hist(symbol=symbol,
                                          start_date=start_date, end_date=end_date,
                                          adjust=adjust_flag)

            if not stock_df.empty:
                # 重命名列以匹配数据库字段
                stock_df = stock_df.rename(columns={
                    '日期': 'date',
                    '开盘': 'open',
                    '最高': 'high',
                    '最低': 'low',
                    '收盘': 'close',
                    '成交量': 'volume',
                    '成交额': 'amount',
                    '换手率': 'turnover',
                    'turnover':'turnover_rate'
                })
                stock_df['symbol'] = symbol
                stock_df['trade_date'] = pd.to_datetime(stock_df['date']).dt.date
                stock_df['adjust_flag'] = adjust_flag

                # 确保数据类型正确
                numeric_columns = ['open', 'high', 'low', 'close', 'volume', 'amount',
                                   'amplitude', 'change_percent', 'change_amount', 'turnover_rate']
                for col in numeric_columns:
                    if col in stock_df.columns:
                        stock_df[col] = pd.to_numeric(stock_df[col], errors='coerce')

                logger.debug(f"成功获取股票 {symbol} 的 {len(stock_df)} 条历史数据")
            else:
                logger.warning(f"股票 {symbol} 没有获取历史数据")

            return stock_df

        except Exception as e:
            logger.error(f"获取股票 {symbol} 日线数据失败: {e}")
            return pd.DataFrame()
    
    def update_single_stock_daily(self, symbol: str) -> bool:
        """
        更新单只股票的日线数据
        
        Args:
            symbol: 股票代码
        
        Returns:
            bool: 是否更新成功
        """
        try:
            logger.info(f"开始更新股票 {symbol} 的日线数据")

            # 获取数据库中该股票最新的交易日期
            start_date = None
            try:
                latest_date = self.repository_manager.stock_daily_repository.get_latest_trade_date(symbol)

                if latest_date:
                    # 从最新日期的下一天开始获取
                    start_date = (latest_date + timedelta(days=1)).strftime('%Y%m%d')
                    logger.info(f"股票 {symbol} 最新数据日期: {latest_date}, 从 {start_date} 开始更新")
                else:
                    # 如果没有数据，获取全部历史数据
                    start_date = None
                    logger.info(f"股票 {symbol} 没有历史数据，获取全部数据")
            except Exception as e:
                logger.error(f"获取股票 {symbol} 最新交易日期失败: {e}")
                start_date = None

            # 获取日线数据
            df = self.get_stock_history_data(symbol, start_date=start_date)

            if not df.empty:
                # 保存数据
                success_count = self.repository_manager.stock_daily_repository.bulk_create_from_dataframe(df)
                logger.info(f"成功保存股票 {symbol} 的 {success_count} 条日线数据")
                
                # 保存更新记录
                if not self._save_update_record(symbol, df['date'].min(), df['date'].max()):
                    logger.warning(f"保存股票 {symbol} 更新记录失败")
            else:
                logger.info(f"股票 {symbol} 没有新的日线数据需要更新")

            # 添加请求延迟，避免过于频繁
            time.sleep(self.request_delay)
            return True

        except Exception as e:
            logger.error(f"更新股票 {symbol} 日线数据失败: {e}")
            return False
    
    def update_all_stocks_daily(self, batch_size: int = 10) -> Dict[str, int]:
        """
        更新所有股票的日线数据
        
        Args:
            batch_size: 批量处理大小
        
        Returns:
            Dict[str, int]: 更新结果统计
        """
        result = {'total': 0, 'success': 0, 'failed': 0}
        
        try:
            logger.info("开始更新所有股票的日线数据...")

            # 获取所有股票
            stocks = self.repository_manager.stock_basic_repository.get_all()
            symbols = [stock.symbol for stock in stocks]
            result['total'] = len(symbols)
            
            logger.info(f"共需要更新 {len(symbols)} 只股票的日线数据")

            # 分批处理，避免内存溢出
            for i in range(0, len(symbols), batch_size):
                batch_symbols = symbols[i:i + batch_size]
                logger.info(
                    f"处理批次 {i // batch_size + 1}/{(len(symbols) - 1) // batch_size + 1}: {len(batch_symbols)} 只股票")

                for symbol in batch_symbols:
                    if self.update_single_stock_daily(symbol):
                        result['success'] += 1
                    else:
                        result['failed'] += 1

                logger.info(f"批次 {i // batch_size + 1} 完成")

                # 批次间延迟
                if i + batch_size < len(symbols):
                    time.sleep(1)

            logger.info(f"所有股票日线数据更新完成，成功: {result['success']}，失败: {result['failed']}")
            return result

        except Exception as e:
            logger.error(f"更新日线数据失败: {e}")
            return result
    
    def _save_update_record(self, symbol: str, start_date: str, end_date: str) -> bool:
        """
        保存股票历史数据更新记录
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            bool: 是否保存成功
        """
        try:
            self.repository_manager.stock_history_success_repository.create_or_update(symbol, start_date, end_date)
            return True
        except Exception as e:
            logger.error(f"保存/更新记录失败: {e}")
            return False
    
    def close(self):
        """
        关闭数据库会话
        """
        if self.db:
            self.db.close()
            self.db = None