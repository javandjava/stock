# repository_manager.py
from sqlalchemy.orm import Session
from .stock_basic_repository import StockBasicRepository
from .stock_daily_repository import StockDailyRepository
from .stock_technical_repository import StockTechnicalRepository
from .stock_history_success_repository import StockHistorySuccessRepository
from .stock_minute_repository import StockMinuteRepository
from .position_repository import PositionRepository
from .trade_record_repository import TradeRecordRepository
from .watch_stock_repository import WatchStockRepository

class RepositoryManager:
    """仓库管理器，统一管理所有数据访问层"""
    
    def __init__(self, session: Session):
        """初始化仓库管理器
        
        Args:
            session: 数据库会话
        """
        self.session = session
        # 懒加载仓库实例
        self._stock_basic_repo = None
        self._stock_daily_repo = None
        self._stock_technical_repo = None
        self._stock_history_success_repo = None
        self._stock_minute_repo = None
        self._position_repo = None
        self._trade_record_repo = None
        self._watch_stock_repo = None
    
    @property
    def stock_basic(self) -> StockBasicRepository:
        """获取股票基本信息仓库"""
        if self._stock_basic_repo is None:
            self._stock_basic_repo = StockBasicRepository(self.session)
        return self._stock_basic_repo
    
    @property
    def stock_daily(self) -> StockDailyRepository:
        """获取股票日线数据仓库"""
        if self._stock_daily_repo is None:
            self._stock_daily_repo = StockDailyRepository(self.session)
        return self._stock_daily_repo
    
    @property
    def stock_technical(self) -> StockTechnicalRepository:
        """获取股票技术指标仓库"""
        if self._stock_technical_repo is None:
            self._stock_technical_repo = StockTechnicalRepository(self.session)
        return self._stock_technical_repo
    
    @property
    def stock_history_success(self) -> StockHistorySuccessRepository:
        """获取股票历史数据成功记录仓库"""
        if self._stock_history_success_repo is None:
            self._stock_history_success_repo = StockHistorySuccessRepository(self.session)
        return self._stock_history_success_repo
    
    @property
    def stock_minute(self) -> StockMinuteRepository:
        """获取股票分钟数据仓库"""
        if self._stock_minute_repo is None:
            self._stock_minute_repo = StockMinuteRepository(self.session)
        return self._stock_minute_repo
    
    @property
    def position(self) -> PositionRepository:
        """获取持仓仓库"""
        if self._position_repo is None:
            self._position_repo = PositionRepository(self.session)
        return self._position_repo
    
    @property
    def trade_record(self) -> TradeRecordRepository:
        """获取交易记录仓库"""
        if self._trade_record_repo is None:
            self._trade_record_repo = TradeRecordRepository(self.session)
        return self._trade_record_repo
    
    @property
    def watch_stock(self) -> WatchStockRepository:
        """获取关注股票仓库"""
        if self._watch_stock_repo is None:
            self._watch_stock_repo = WatchStockRepository(self.session)
        return self._watch_stock_repo
    
    def close(self):
        """关闭数据库会话"""
        if self.session:
            self.session.close()
            self.session = None
            # 清空所有仓库实例
            self._stock_basic_repo = None
            self._stock_daily_repo = None
            self._stock_technical_repo = None
            self._stock_history_success_repo = None
            self._stock_minute_repo = None
            self._position_repo = None
            self._trade_record_repo = None
            self._watch_stock_repo = None