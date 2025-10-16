from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, ForeignKey,insert,text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import pymysql
from contextlib import contextmanager

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'port': 3310,
    'user': 'stock',
    'password': 'stock2025',
    'database': 'stock',
    'charset': 'utf8mb4'
}

# 创建数据库连接 URL
DATABASE_URL = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}?charset={DB_CONFIG['charset']}"

# 创建引擎
engine = create_engine(
    DATABASE_URL,
    echo=False,  # 显示执行的 SQL 语句（开发时有用）
    pool_size=5,  # 连接池大小
    max_overflow=10,  # 最大溢出连接数
    pool_pre_ping=True  # 连接前检查连接是否有效
)

# 创建基类
Base = declarative_base()

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# 获取会话的函数
@contextmanager
def get_db():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def add(data):
    with get_db() as session:
        session.add(data)

def clear_table(C):
    with get_db() as session:
        session.execute(text("truncate table "+C.__tablename__))

def batch_add(datas,C):
    """使用 SQLAlchemy Core 批量插入 - 最高性能"""
    db = SessionLocal()
    try:
        stmt = insert(C.__table__).values(datas)
        db.execute(stmt)
        db.commit()
        print(f"成功插入 {len(datas)} 条记录")
    except Exception as e:
        db.rollback()
        print(f"插入失败: {e}")
    finally:
        db.close()

def clean_insert_datas(datas:list,table_class)->list:
    columns = [col.name for col in table_class.__table__.columns]

    # 获取自增长主键列名
    autoinc_columns = [
        col.name for col in table_class.__table__.columns
        if col.primary_key and col.autoincrement
    ]

    cleaned_datas=[]
    for d in datas:
        cleaned_data={}
        for key, value in d.items():
            if key in columns and key not in autoinc_columns and value is not None:
                cleaned_data[key] = value
            cleaned_datas.append(cleaned_data)
    return cleaned_datas

def clean_insert_data(data: dict, table_class) -> dict:
    """清洗插入数据，移除自增长字段和None值"""
    # 获取表的所有列名
    columns = [col.name for col in table_class.__table__.columns]

    # 获取自增长主键列名
    autoinc_columns = [
        col.name for col in table_class.__table__.columns
        if col.primary_key and col.autoincrement
    ]

    # 过滤数据
    cleaned_data = {}
    for key, value in data.items():
        if key in columns and key not in autoinc_columns and value is not None:
            cleaned_data[key] = value

    return cleaned_data