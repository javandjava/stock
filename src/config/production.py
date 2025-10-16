# config/production.py
from .base import BaseConfig


class ProductionConfig(BaseConfig):
    """生产环境配置"""

    ENV = 'production'
    DEBUG = False

    # 生产环境数据库配置
    DB_HOST = 'prod-db.example.com'
    DB_PORT = 3306
    DB_USER = 'prod_user'
    DB_PASSWORD = 'prod_password_secure'
    DB_NAME = 'stock_quant_prod'

    # 生产环境设置较大的连接池
    DB_POOL_SIZE = 10
    DB_MAX_OVERFLOW = 20

    # 生产环境设置较多的线程数
    MAX_WORKERS = 15

    # 生产环境设置较短的请求延迟，提高效率
    REQUEST_DELAY = 0.05

    # 生产环境可以设置重试机制
    MAX_RETRIES = 3
    RETRY_DELAY = 1