# config/base.py
import os
from typing import Dict, Any


class BaseConfig:
    """基础配置类"""

    # 项目根目录
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # 环境标识
    ENV = 'development'
    DEBUG = False
    TESTING = False

    # 数据库配置
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = 'password'
    DB_NAME = 'stock_quant'
    DB_CHARSET = 'utf8mb4'

    # 连接池配置
    DB_POOL_SIZE = 5
    DB_MAX_OVERFLOW = 10
    DB_POOL_RECYCLE = 3600
    DB_POOL_TIMEOUT = 30

    # 线程配置
    MAX_WORKERS = 10

    # 数据获取配置
    REQUEST_DELAY = 0.1  # 请求延迟，避免过于频繁
    BATCH_SIZE = 100  # 批量处理大小

    @property
    def database_url(self) -> str:
        """生成数据库连接URL"""
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset={self.DB_CHARSET}"

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'ENV': self.ENV,
            'DEBUG': self.DEBUG,
            'TESTING': self.TESTING,
            'DB_HOST': self.DB_HOST,
            'DB_PORT': self.DB_PORT,
            'DB_USER': self.DB_USER,
            'DB_NAME': self.DB_NAME,
            'DB_POOL_SIZE': self.DB_POOL_SIZE,
            'DB_MAX_OVERFLOW': self.DB_MAX_OVERFLOW,
            'MAX_WORKERS': self.MAX_WORKERS,
            'REQUEST_DELAY': self.REQUEST_DELAY,
            'BATCH_SIZE': self.BATCH_SIZE
        }