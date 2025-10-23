import logging
from typing import List
from datetime import datetime
from sqlalchemy.orm import Session

from src.models import Base
from src.db.database import engine, get_db
from src.repositories.repository_manager import RepositoryManager

logger = logging.getLogger(__name__)


class DbInitializationService:
    """
    数据库初始化服务类
    负责数据库表的创建、初始化数据等操作
    """
    
    def __init__(self, db: Session = None):
        """
        初始化数据库初始化服务
        
        Args:
            db: 数据库会话，如果为None则会获取新的会话
        """
        self.db = db if db else next(get_db())
        self.repository_manager = RepositoryManager(self.db)
    
    def create_tables(self) -> bool:
        """
        创建所有数据库表
        
        Returns:
            bool: 是否成功创建表
        """
        try:
            logger.info("开始创建数据库表...")
            Base.metadata.create_all(bind=engine)
            logger.info("数据库表创建成功")
            return True
        except Exception as e:
            logger.error(f"创建数据库表失败: {str(e)}")
            return False
    
    def drop_tables(self) -> bool:
        """
        删除所有数据库表
        
        Returns:
            bool: 是否成功删除表
        """
        try:
            logger.info("开始删除数据库表...")
            Base.metadata.drop_all(bind=engine)
            logger.info("数据库表删除成功")
            return True
        except Exception as e:
            logger.error(f"删除数据库表失败: {str(e)}")
            return False
    
    def reset_database(self) -> bool:
        """
        重置数据库（先删除所有表，再创建所有表）
        
        Returns:
            bool: 是否成功重置数据库
        """
        try:
            logger.info("开始重置数据库...")
            self.drop_tables()
            self.create_tables()
            logger.info("数据库重置成功")
            return True
        except Exception as e:
            logger.error(f"重置数据库失败: {str(e)}")
            return False
    
    def test_connection(self) -> bool:
        """
        测试数据库连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            logger.info("测试数据库连接...")
            # 尝试执行一个简单的查询
            self.db.execute("SELECT 1")
            logger.info("数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"数据库连接失败: {str(e)}")
            return False
    
    def get_table_list(self) -> List[str]:
        """
        获取数据库中所有表的列表
        
        Returns:
            List[str]: 表名列表
        """
        try:
            inspector = engine.inspect()
            tables = inspector.get_table_names()
            logger.info(f"获取到 {len(tables)} 个表")
            return tables
        except Exception as e:
            logger.error(f"获取表列表失败: {str(e)}")
            return []
    
    def close(self):
        """
        关闭数据库会话
        """
        if self.db:
            self.db.close()
            self.db = None