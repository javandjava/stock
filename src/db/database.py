# db/database.py
from sqlalchemy import create_engine,text
from sqlalchemy.orm import sessionmaker
from .base import Base
from config import get_config
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, config=None):
        """
        初始化数据库管理器

        Args:
            config: 配置对象，如果为None则使用默认配置
        """
        self.config = config or get_config()
        self.engine = None
        self.SessionLocal = None

    def init_engine(self):
        """初始化数据库引擎"""
        try:
            self.engine = create_engine(
                self.config.database_url,
                pool_size=self.config.DB_POOL_SIZE,
                max_overflow=self.config.DB_MAX_OVERFLOW,
                pool_recycle=self.config.DB_POOL_RECYCLE,
                pool_timeout=self.config.DB_POOL_TIMEOUT,
                pool_pre_ping=True,
                echo=self.config.DEBUG  # 调试模式下显示SQL
            )
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            logger.info(f"数据库引擎初始化成功 - 环境: {self.config.ENV}")
            logger.info(
                f"数据库连接: {self.config.DB_USER}@{self.config.DB_HOST}:{self.config.DB_PORT}/{self.config.DB_NAME}")
        except Exception as e:
            logger.error(f"数据库引擎初始化失败: {e}")
            raise

    def create_tables(self):
        """创建所有表"""
        if self.engine is None:
            self.init_engine()

        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("数据库表创建成功")
        except Exception as e:
            logger.error(f"创建数据库表失败: {e}")
            raise

    def get_session(self):
        """获取数据库会话"""
        if self.SessionLocal is None:
            self.init_engine()
        return self.SessionLocal()

    def drop_tables(self):
        """删除所有表（谨慎使用）"""
        if self.engine is None:
            self.init_engine()

        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("数据库表删除成功")
        except Exception as e:
            logger.error(f"删除数据库表失败: {e}")
            raise

    def test_connection(self):
        """测试数据库连接"""
        session = self.get_session()
        try:
            # 执行一个简单的查询来测试连接
            result = session.execute("SELECT 1")
            logger.info("数据库连接测试成功")
            return True
        except Exception as e:
            logger.error(f"数据库连接测试失败: {e}")
            return False
        finally:
            session.close()

    def truncate_table(self, table_class):
        """清空表数据"""
        session = self.get_session()
        try:
            session.execute(text(f"truncate table {table_class.__tablename__}"))
            session.commit()
            logger.info(f"成功清空表: {table_class.__tablename__}")
        except Exception as e:
            session.rollback()
            logger.error(f"清空表失败: {e}")
        finally:
            session.close()
