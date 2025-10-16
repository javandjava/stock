# config/testing.py
from .base import BaseConfig


class TestingConfig(BaseConfig):
    """测试环境配置"""

    ENV = 'testing'
    DEBUG = True
    TESTING = True

    # 测试环境数据库配置（可以使用内存数据库或测试数据库）
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'test_user'
    DB_PASSWORD = 'test_password'
    DB_NAME = 'stock_quant_test'

    # 测试环境设置较小的连接池
    DB_POOL_SIZE = 2
    DB_MAX_OVERFLOW = 3

    # 测试环境设置较少的线程数
    MAX_WORKERS = 3

    # 测试环境可以设置较短的请求延迟
    REQUEST_DELAY = 0