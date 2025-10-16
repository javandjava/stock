# technical_analyzer.py
import pandas as pd
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class TechnicalAnalyzer:
    """
    股票技术指标计算类
    用于计算各种常用的股票技术分析指标
    """
    
    def __init__(self):
        """初始化技术指标计算器"""
        pass
    
    def calculate_ma(self, df: pd.DataFrame, periods: list = None) -> pd.DataFrame:
        """
        计算移动平均线
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'close'列
            periods: 移动平均周期列表，默认计算[5, 10, 20, 60]
        
        Returns:
            包含计算结果的DataFrame
        """
        if periods is None:
            periods = [5, 10, 20, 60]
        
        result = df.copy()
        for period in periods:
            result[f'ma_{period}'] = df['close'].rolling(window=period).mean()
        
        return result
    
    def calculate_macd(self, df: pd.DataFrame, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> pd.DataFrame:
        """
        计算MACD指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'close'列
            fast_period: 快线周期，默认12
            slow_period: 慢线周期，默认26
            signal_period: 信号线周期，默认9
        
        Returns:
            包含计算结果的DataFrame，新增列: macd_dif, macd_dea, macd_histogram
        """
        result = df.copy()
        
        # 计算快线和慢线的指数移动平均线
        ema_fast = df['close'].ewm(span=fast_period, adjust=False).mean()
        ema_slow = df['close'].ewm(span=slow_period, adjust=False).mean()
        
        # 计算DIF值
        result['macd_dif'] = ema_fast - ema_slow
        
        # 计算DEA值
        result['macd_dea'] = result['macd_dif'].ewm(span=signal_period, adjust=False).mean()
        
        # 计算MACD柱状图
        result['macd_histogram'] = (result['macd_dif'] - result['macd_dea']) * 2
        
        return result
    
    def calculate_kdj(self, df: pd.DataFrame, n: int = 9, m1: int = 3, m2: int = 3) -> pd.DataFrame:
        """
        计算KDJ指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'high', 'low', 'close'列
            n: RSV计算周期，默认9
            m1: K值平滑周期，默认3
            m2: D值平滑周期，默认3
        
        Returns:
            包含计算结果的DataFrame，新增列: kdj_k, kdj_d, kdj_j
        """
        result = df.copy()
        
        # 计算RSV值
        low_n = df['low'].rolling(window=n).min()
        high_n = df['high'].rolling(window=n).max()
        rsv = (df['close'] - low_n) / (high_n - low_n) * 100
        
        # 计算K值
        result['kdj_k'] = rsv.ewm(com=m1-1, adjust=False).mean()
        
        # 计算D值
        result['kdj_d'] = result['kdj_k'].ewm(com=m2-1, adjust=False).mean()
        
        # 计算J值
        result['kdj_j'] = 3 * result['kdj_k'] - 2 * result['kdj_d']
        
        return result
    
    def calculate_rsi(self, df: pd.DataFrame, periods: list = None) -> pd.DataFrame:
        """
        计算RSI指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'close'列
            periods: RSI计算周期列表，默认计算[6, 12, 24]
        
        Returns:
            包含计算结果的DataFrame，新增列: rsi_{period}
        """
        if periods is None:
            periods = [6, 12, 24]
        
        result = df.copy()
        delta = df['close'].diff()
        
        for period in periods:
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            
            # 计算RS和RSI
            rs = gain / loss
            result[f'rsi_{period}'] = 100 - (100 / (1 + rs))
        
        return result
    
    def calculate_obv(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算OBV指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'close', 'volume'列
        
        Returns:
            包含计算结果的DataFrame，新增列: obv
        """
        result = df.copy()
        
        # 计算价格变化方向
        change = df['close'].diff()
        direction = np.where(change > 0, 1, np.where(change < 0, -1, 0))
        
        # 计算OBV
        obv = df['volume'] * direction
        result['obv'] = obv.cumsum()
        
        return result
    
    def calculate_vrsi(self, df: pd.DataFrame, periods: list = None) -> pd.DataFrame:
        """
        计算成交量RSI指标(VRSI)
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'volume'列
            periods: VRSI计算周期列表，默认计算[6, 12]
        
        Returns:
            包含计算结果的DataFrame，新增列: vrsi_{period}
        """
        if periods is None:
            periods = [6, 12]
        
        result = df.copy()
        volume_delta = df['volume'].diff()
        
        for period in periods:
            volume_gain = (volume_delta.where(volume_delta > 0, 0)).rolling(window=period).mean()
            volume_loss = (-volume_delta.where(volume_delta < 0, 0)).rolling(window=period).mean()
            
            # 计算VR和VRSI
            vr = volume_gain / volume_loss
            result[f'vrsi_{period}'] = 100 - (100 / (1 + vr))
        
        return result
    
    def calculate_bollinger_bands(self, df: pd.DataFrame, period: int = 20, num_std: float = 2) -> pd.DataFrame:
        """
        计算布林带指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'close'列
            period: 计算周期，默认20
            num_std: 标准差倍数，默认2
        
        Returns:
            包含计算结果的DataFrame，新增列: boll_middle, boll_upper, boll_lower
        """
        result = df.copy()
        
        # 计算中轨（移动平均线）
        result['boll_middle'] = df['close'].rolling(window=period).mean()
        
        # 计算标准差
        rolling_std = df['close'].rolling(window=period).std()
        
        # 计算上轨和下轨
        result['boll_upper'] = result['boll_middle'] + (rolling_std * num_std)
        result['boll_lower'] = result['boll_middle'] - (rolling_std * num_std)
        
        return result
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算所有技术指标
        
        Args:
            df: 包含股票价格数据的DataFrame，必须有'open', 'high', 'low', 'close', 'volume'列
        
        Returns:
            包含所有计算结果的DataFrame
        """
        try:
            # 创建副本并转换必要的数值列为float类型，避免decimal.Decimal和float类型不匹配的问题
            result = df.copy()
            
            # 转换必要的数值列到float类型
            numeric_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_columns:
                if col in result.columns:
                    result[col] = result[col].astype(float)
            
            # 按顺序计算所有指标
            result = self.calculate_ma(result)
            result = self.calculate_macd(result)
            result = self.calculate_kdj(result)
            result = self.calculate_rsi(result)
            result = self.calculate_obv(result)
            result = self.calculate_vrsi(result)
            result = self.calculate_bollinger_bands(result)
            
            return result
        except Exception as e:
            logger.error(f"计算技术指标失败: {e}")
            raise
    
    def prepare_data_for_db(self, symbol: str, df: pd.DataFrame) -> list:
        """
        准备数据用于存储到数据库
        
        Args:
            symbol: 股票代码
            df: 包含技术指标计算结果的DataFrame
        
        Returns:
            可用于批量插入数据库的字典列表
        """
        data_list = []
        
        for _, row in df.iterrows():
            # 检查关键列是否存在且不为空
            if pd.notna(row.get('trade_date')) and pd.notna(row.get('close')):
                tech_data = {
                    'symbol': symbol,
                    'trade_date': row['trade_date']
                }
                
                # 定义指标列分组和对应的保留小数位
                indicator_groups = [
                    {'cols': ['ma_5', 'ma_10', 'ma_20', 'ma_60'], 'decimals': 3},
                    {'cols': ['macd_dif', 'macd_dea', 'macd_histogram'], 'decimals': 4},
                    {'cols': ['kdj_k', 'kdj_d', 'kdj_j'], 'decimals': 4},
                    {'cols': ['rsi_6', 'rsi_12', 'rsi_24'], 'decimals': 4},
                    {'cols': ['obv'], 'decimals': 2},
                    {'cols': ['vrsi_6', 'vrsi_12'], 'decimals': 4},
                    {'cols': ['boll_upper', 'boll_middle', 'boll_lower'], 'decimals': 3}
                ]
                
                # 处理所有指标列
                for group in indicator_groups:
                    for col in group['cols']:
                        if col in row and pd.notna(row[col]):
                            try:
                                # 确保转换为float类型，处理可能的decimal.Decimal值
                                tech_data[col] = round(float(row[col]), group['decimals'])
                            except (TypeError, ValueError) as e:
                                logger.warning(f"转换列 {col} 的值失败: {e}，跳过该值")
                
                data_list.append(tech_data)
        
        return data_list