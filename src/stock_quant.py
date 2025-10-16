import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sqlalchemy.sql import func
import time
import logging

# 使用绝对导入
from db.database import DatabaseManager
from thread_manager import ThreadPoolManager
from models.stock_basic import StockBasic
from models.stock_daily import StockDaily
from models.stock_history_success import StockHistorySuccess
from config import get_config
from technical_analyzer import TechnicalAnalyzer
logger = logging.getLogger(__name__)

class StockQuantSystem:
    def __init__(self, config=None):
        self.config = config or get_config()
        self.db_manager = DatabaseManager(config)
        self.thread_pool = ThreadPoolManager(max_workers=self.config.MAX_WORKERS)
        self.tech_analyzer = TechnicalAnalyzer()
    
    def get_sh_stocks(self):
        """获取上交所股票列表"""
        try:
            stock_df = ak.stock_info_sh_name_code(symbol="主板A股")
            logger.info(f"获取到 {len(stock_df)} 只上交所股票")
            stocks = []
            for _, row in stock_df.iterrows():
                stocks.append({
                    'symbol': row['证券代码'],
                    'name': row['证券简称'],
                    'exchange': 'SH'
                })
            return stocks
        except Exception as e:
            logger.error(f"获取上交所股票列表失败: {e}")
            return []

    def get_sz_stocks(self):
        """获取深交所股票列表"""
        try:
            stock_df = ak.stock_info_sz_name_code(symbol="A股列表")
            logger.info(f"获取到 {len(stock_df)} 只深交所股票")
            stocks = []
            for _, row in stock_df.iterrows():
                stocks.append({
                    'symbol': row['A股代码'],
                    'name': row['A股简称'],
                    'exchange': 'SZ'
                })
            return stocks
        except Exception as e:
            logger.error(f"获取深交所股票列表失败: {e}")
            return []

    def update_all_stocks(self):
        """更新所有股票代码"""
        logger.info("开始更新股票代码...")

        sh_stocks = self.get_sh_stocks()
        sz_stocks = self.get_sz_stocks()

        all_stocks = sh_stocks + sz_stocks

        session = self.db_manager.get_session()
        try:
            for stock in all_stocks:
                existing = session.query(StockBasic).filter_by(symbol=stock['symbol']).first()
                if existing:
                    existing.name = stock['name']
                    existing.exchange = stock['exchange']
                else:
                    new_stock = StockBasic(
                        symbol=stock['symbol'],
                        name=stock['name'],
                        exchange=stock['exchange'],
                        list_date=datetime.now().date()
                    )
                    session.add(new_stock)

            session.commit()
            logger.info(f"成功保存 {len(all_stocks)} 只股票到数据库")
        except Exception as e:
            session.rollback()
            logger.error(f"保存股票失败: {e}")
        finally:
            session.close()

        return all_stocks

    def run_daily_tasks(self):
        """运行每日任务"""
        logger.info("开始执行每日任务...")

        # 更新股票代码
        stocks = self.update_all_stocks()

        logger.info(f"每日任务执行完成，共处理 {len(stocks)} 只股票")

    def get_stock_history_data(self, symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        获取股票日线数据

        Args:
            symbol: 股票代码
            start_date: 开始日期，格式：YYYYMMDD
            end_date: 结束日期，格式：YYYYMMDD

        Returns:
            DataFrame: 包含日线数据的DataFrame
        """
        adjust_flag='hfq'
        try:
            # 先查询数据库中该股票的最大trade_date
            db_start_date = None
            session = None
            try:
                session = self.db_manager.get_session()
                # 查询该股票在stock_daily表中的最大trade_date
                max_date = session.query(func.max(StockDaily.trade_date)).filter_by(symbol=symbol).scalar()
                
                if max_date:
                    # 如果存在数据，设置db_start_date为最大日期+1
                    next_date = max_date + timedelta(days=1)
                    db_start_date = next_date.strftime('%Y%m%d')
                    logger.info(f"股票 {symbol} 已有数据，从 {db_start_date} 开始更新")
                else:
                    logger.info(f"股票 {symbol} 无历史数据，使用初始开始日期")
            except Exception as e:
                logger.error(f"查询股票 {symbol} 最大日期失败: {e}")
            finally:
                if session:
                    session.close()
            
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
                stock_df['adjust_flag']=adjust_flag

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

    def save_daily_data(self, symbol: str, df: pd.DataFrame):
        """
        保存日线数据到数据库

        Args:
            symbol: 股票代码
            df: 包含日线数据的DataFrame
        """
        if df.empty:
            logger.warning(f"股票 {symbol} 没有数据需要保存")
            return

        session = self.db_manager.get_session()
        success_count = 0

        try:
            for _, row in df.iterrows():
                # 检查记录是否已存在
                existing = session.query(StockDaily).filter_by(
                    symbol=symbol,
                    trade_date=row['trade_date']
                ).first()

                if existing:
                    # 更新现有记录
                    existing.open = float(row['open']) if pd.notna(row.get('open')) else None
                    existing.high = float(row['high']) if pd.notna(row.get('high')) else None
                    existing.low = float(row['low']) if pd.notna(row.get('low')) else None
                    existing.close = float(row['close']) if pd.notna(row.get('close')) else None
                    existing.volume = int(row['volume']) if pd.notna(row.get('volume')) else None
                    existing.amount = float(row['amount']) if pd.notna(row.get('amount')) else None
                    existing.turnover_rate = float(row['turnover_rate']) if pd.notna(row.get('turnover_rate')) else None
                else:
                    # 创建新记录
                    daily_data = StockDaily(
                        symbol=symbol,
                        trade_date=row['trade_date'],
                        open=float(row['open']) if pd.notna(row.get('open')) else None,
                        high=float(row['high']) if pd.notna(row.get('high')) else None,
                        low=float(row['low']) if pd.notna(row.get('low')) else None,
                        close=float(row['close']) if pd.notna(row.get('close')) else None,
                        volume=int(row['volume']) if pd.notna(row.get('volume')) else None,
                        amount=float(row['amount']) if pd.notna(row.get('amount')) else None,
                        turnover_rate=float(row['turnover_rate']) if pd.notna(row.get('turnover_rate')) else None,
                        adjust_flag='hfq'  # 后复权
                    )
                    session.add(daily_data)

                success_count += 1

            session.commit()
            logger.info(f"成功保存股票 {symbol} 的 {success_count} 条日线数据")

        except Exception as e:
            session.rollback()
            logger.error(f"保存股票 {symbol} 日线数据失败: {e}")
        finally:
            session.close()

    def update_single_stock_daily(self, symbol: str):
        """
        更新单只股票的日线数据

        Args:
            symbol: 股票代码
        """
        try:
            logger.info(f"开始更新股票 {symbol} 的日线数据")

            # 获取数据库中该股票最新的交易日期
            session = self.db_manager.get_session()
            try:
                latest_record = session.query(StockDaily).filter_by(symbol=symbol) \
                    .order_by(StockDaily.trade_date.desc()).first()

                if latest_record:
                    # 从最新日期的下一天开始获取
                    start_date = (latest_record.trade_date + timedelta(days=1)).strftime('%Y%m%d')
                    logger.info(f"股票 {symbol} 最新数据日期: {latest_record.trade_date}, 从 {start_date} 开始更新")
                else:
                    # 如果没有数据，获取全部历史数据
                    start_date = None
                    logger.info(f"股票 {symbol} 没有历史数据，获取全部数据")

            finally:
                session.close()

            # 获取日线数据
            df = self.get_stock_daily_data(symbol, start_date=start_date)

            if not df.empty:
                # 保存数据
                self.save_daily_data(symbol, df)
            else:
                logger.info(f"股票 {symbol} 没有新的日线数据需要更新")

            # 添加请求延迟，避免过于频繁
            time.sleep(self.config.REQUEST_DELAY)

        except Exception as e:
            logger.error(f"更新股票 {symbol} 日线数据失败: {e}")

    def update_all_daily_data(self, batch_size: int = None):
        """
        更新所有股票的日线数据（多线程）

        Args:
            batch_size: 批量处理大小，如果为None则使用配置中的默认值
        """
        if batch_size is None:
            batch_size = self.config.BATCH_SIZE

        logger.info("开始更新所有股票的日线数据...")

        session = self.db_manager.get_session()
        try:
            # 获取所有正常状态的股票
            stocks = session.query(StockBasic).filter_by(status=1).all()
            symbols = [stock.symbol for stock in stocks]

            logger.info(f"共需要更新 {len(symbols)} 只股票的日线数据")

            # 分批处理，避免内存溢出
            for i in range(0, len(symbols), batch_size):
                batch_symbols = symbols[i:i + batch_size]
                logger.info(
                    f"处理批次 {i // batch_size + 1}/{(len(symbols) - 1) // batch_size + 1}: {len(batch_symbols)} 只股票")

                futures = []
                for symbol in batch_symbols:
                    future = self.thread_pool.submit_task(self.update_single_stock_daily, symbol)
                    futures.append(future)

                # 等待当前批次完成
                self.thread_pool.wait_completion(futures)

                logger.info(f"批次 {i // batch_size + 1} 完成")

                # 批次间延迟
                if i + batch_size < len(symbols):
                    time.sleep(1)

            logger.info("所有股票日线数据更新完成")

        except Exception as e:
            logger.error(f"更新日线数据失败: {e}")
        finally:
            session.close()

    def get_all_stocks_full_history(self, batch_size: int = None, start_index: int = 0, count: int = None):
        """
        获取股票的完整历史数据（从1990年1月1日至今）
        使用多线程方式，按股票代码排序获取指定范围的股票

        Args:
            batch_size: 批量处理大小
            start_index: 起始位置，从0开始
            count: 获取的股票数量，如果为None则获取从start_index开始的所有股票
        """
        if batch_size is None:
            batch_size = self.config.BATCH_SIZE

        logger.info("开始获取股票的完整历史数据...")
        logger.info(f"时间范围: 1990-01-01 至 {datetime.now().strftime('%Y-%m-%d')}")
        logger.info(f"起始位置: {start_index}, 获取数量: {'全部' if count is None else count}")

        # 设置固定的开始和结束日期
        start_date = "19900101"
        end_date = datetime.now().strftime("%Y%m%d")

        session = self.db_manager.get_session()
        try:
            # 首先查询总共有多少只正常状态的股票
            total_stocks = session.query(func.count(StockBasic.symbol)).filter_by(status=1).scalar()
            logger.info(f"总共有 {total_stocks} 只正常状态的股票")
            
            # 使用offset和limit直接在数据库层面获取指定范围的股票
            query = session.query(StockBasic).filter_by(status=1).order_by(StockBasic.symbol)
            
            # 应用offset
            query = query.offset(start_index)
            
            # 应用limit，如果count为None则不限制
            if count is not None:
                query = query.limit(count)
            
            # 执行查询
            stocks = query.all()
            symbols = [stock.symbol for stock in stocks]
            
            logger.info(f"本次需要获取 {len(symbols)} 只股票的完整历史数据")

            # 分批处理
            total_batches = (len(symbols) - 1) // batch_size + 1
            logger.info(f"总批次: {total_batches}")
            
            for batch_idx in range(0, len(symbols), batch_size):
                batch_symbols = symbols[batch_idx:batch_idx + batch_size]
                current_batch = batch_idx // batch_size + 1
                logger.info(f"处理批次 {current_batch}/{total_batches}: {len(batch_symbols)} 只股票")

                # 为当前批次创建任务
                futures = []
                for symbol in batch_symbols:
                    future = self.thread_pool.submit_task(
                        self.get_single_stock_full_history,
                        symbol, start_date, end_date
                    )
                    futures.append(future)

                # 等待当前批次完成，显示进度
                self.thread_pool.wait_completion(futures, len(batch_symbols))

                logger.info(f"批次 {current_batch} 完成")

                # 批次间延迟，避免对数据源造成过大压力
                if batch_idx + batch_size < len(symbols):
                    logger.info("批次间暂停...")
                    time.sleep(5)

            logger.info("全部股票完整历史数据获取完成")

        except Exception as e:
            logger.error(f"获取完整历史数据失败: {e}")
        finally:
            session.close()

    def get_single_stock_full_history(self, symbol: str, start_date: str, end_date: str)->pd.DataFrame:
        """
        获取单只股票的完整历史数据（内部方法，供多线程调用）

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        """
        try:
            logger.debug(f"获取股票 {symbol} 的完整历史数据: {start_date} 至 {end_date}")

            # 直接获取完整历史数据，检查数据库中的现有数据
            df = self.get_stock_history_data(symbol, start_date=start_date, end_date=end_date)

            if not df.empty:
                # 保存完整数据（会覆盖现有数据）
                self.save_daily_data(symbol, df)
                # 保存成功数据
                self.save_update_record(symbol, start_date, end_date)
                logger.info(f"股票 {symbol} 获取到 {len(df)} 条历史数据")
            else:
                logger.warning(f"股票 {symbol} 没有获取到历史数据")
            # 请求延迟
            return df
        except Exception as e:
            logger.error(f"获取股票 {symbol} 完整历史数据失败: {e}")
            return None
    
    def save_update_record(self, symbol: str, start_date: str, end_date: str):
        """
        保存或更新股票历史数据更新记录
        如果表中已有该股票的记录，则更新start_date和end_date；否则插入新记录

        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
        """
        session = self.db_manager.get_session()
        try:
            # 先查询是否已存在该股票的记录
            record = session.query(StockHistorySuccess).filter_by(symbol=symbol).first()
            
            if record:
                # 存在则更新记录
                record.start_date = start_date
                record.end_date = end_date
                logger.info(f"更新股票 {symbol} 的历史数据记录: {start_date} 到 {end_date}")
            else:
                # 不存在则插入新记录
                record = StockHistorySuccess(
                    symbol=symbol,
                    start_date=start_date,
                    end_date=end_date,
                )
                session.add(record)
                logger.info(f"新增股票 {symbol} 的历史数据记录: {start_date} 到 {end_date}")
            
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"保存/更新记录失败: {e}")
        finally:
            session.close()
    
    def calculate_stock_technical(self, symbol: str) -> bool:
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
            session = self.db_manager.get_session()
            try:
                # 查询该股票的所有日线数据，按日期排序
                daily_data = session.query(StockDaily).filter_by(symbol=symbol)\
                    .order_by(StockDaily.trade_date.asc()).all()
                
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
            finally:
                session.close()
            
            # 计算技术指标
            try:
                tech_df = self.tech_analyzer.calculate_all_indicators(df)
                logger.info(f"成功计算股票 {symbol} 的技术指标")
            except Exception as e:
                logger.error(f"计算股票 {symbol} 技术指标失败: {e}")
                return False
            
            # 准备数据用于数据库存储
            tech_data_list = self.tech_analyzer.prepare_data_for_db(symbol, tech_df)
            
            # 保存到数据库
            session = self.db_manager.get_session()
            try:
                # 导入StockTechnical模型
                from models.stock_technical import StockTechnical
                
                for tech_data in tech_data_list:
                    # 检查是否已存在该日期的技术指标数据
                    existing = session.query(StockTechnical).filter_by(
                        symbol=symbol,
                        trade_date=tech_data['trade_date']
                    ).first()
                    
                    if existing:
                        # 更新现有记录
                        for key, value in tech_data.items():
                            if key not in ['symbol', 'trade_date']:
                                setattr(existing, key, value)
                    else:
                        # 创建新记录
                        new_tech = StockTechnical(**tech_data)
                        session.add(new_tech)
                
                session.commit()
                logger.info(f"成功保存股票 {symbol} 的技术指标数据")
                return True
                
            except Exception as e:
                session.rollback()
                logger.error(f"保存股票 {symbol} 技术指标数据失败: {e}")
                return False
            finally:
                session.close()
                
        except Exception as e:
            logger.error(f"处理股票 {symbol} 技术指标时发生未知错误: {e}")
            return False
    
    def calculate_all_stocks_technical(self, start_index: int = 0, count: int = None) -> dict:
        """
        计算多只股票的技术指标
        
        Args:
            start_index: 起始股票索引
            count: 要计算的股票数量
            
        Returns:
            dict: 计算结果统计 {total: 总数, success: 成功数, failed: 失败数}
        """
        result = {'total': 0, 'success': 0, 'failed': 0}
        
        try:
            logger.info(f"开始计算股票技术指标，起始索引: {start_index}，限制数量: {'全部' if count is None else count}")
            
            # 获取股票列表
            session = self.db_manager.get_session()
            try:
                # 使用offset和limit获取指定范围的股票
                query = session.query(StockBasic).filter_by(status=1).order_by(StockBasic.symbol)
                query = query.offset(start_index)
                if count is not None:
                    query = query.limit(count)
                
                stocks = query.all()
                symbols = [stock.symbol for stock in stocks]
                result['total'] = len(symbols)
                logger.info(f"需要计算 {len(symbols)} 只股票的技术指标")
                
            except Exception as e:
                logger.error(f"获取股票列表失败: {e}")
                return result
            finally:
                session.close()
            
            # 逐个计算每只股票的技术指标
            for i, symbol in enumerate(symbols, 1):
                logger.info(f"处理股票 {i}/{len(symbols)}: {symbol}")
                
                if self.calculate_stock_technical(symbol):
                    result['success'] += 1
                else:
                    result['failed'] += 1
                
                # 避免频繁操作数据库，每处理5只股票暂停1秒
                if i % 5 == 0 and i < len(symbols):
                    time.sleep(1)
            
            logger.info(f"技术指标计算完成，总计: {result['total']}，成功: {result['success']}，失败: {result['failed']}")
            return result
            
        except Exception as e:
            logger.error(f"批量计算技术指标时发生未知错误: {e}")
            return result