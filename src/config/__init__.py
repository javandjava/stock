# config/__init__.py
import os
from .base import BaseConfig
from .development import DevelopmentConfig
from .production import ProductionConfig
from .testing import TestingConfig


def get_config(env: str = None) -> BaseConfig:
    """
    根据环境获取配置

    Args:
        env: 环境名称 (development, production, testing)

    Returns:
        配置对象
    """
    if env is None:
        env = os.getenv('STOCK_QUANT_ENV', 'development')

    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }

    config_class = config_map.get(env.lower(), DevelopmentConfig)
    return config_class()


# 全局配置实例
config = get_config()

__all__ = ['get_config', 'config', 'BaseConfig', 'DevelopmentConfig', 'ProductionConfig', 'TestingConfig']