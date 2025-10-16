# config/development.py
from .base import BaseConfig


class DevelopmentConfig(BaseConfig):
    """开发环境配置"""

    ENV = 'development'
    DEBUG = False #True

    # 开发环境数据库配置
    DB_HOST = 'localhost'
    DB_PORT = 3310
    DB_USER = 'stock'
    DB_PASSWORD = 'Stock2025'
    DB_NAME = 'stock'

    # 开发环境可以设置较小的连接池
    DB_POOL_SIZE = 3
    DB_MAX_OVERFLOW = 5

    # 开发环境可以设置较少的线程数
    MAX_WORKERS = 5

    # 开发环境可以设置较长的请求延迟，避免被封
    REQUEST_DELAY = 0.2