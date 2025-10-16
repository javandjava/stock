# 股票量化交易系统

## 项目介绍

这是一个基于Python的股票量化交易系统，使用AkShare获取股票数据，SQLAlchemy操作MySQL数据库，支持多线程数据处理和技术指标计算。

## 技术栈

- **Python**: 3.9.4
- **数据库**: MySQL 8.3.0
- **ORM**: SQLAlchemy
- **数据源**: AkShare
- **数据处理**: Pandas, NumPy
- **多线程**: ThreadPoolExecutor

## 目录结构

```
stock_quant_system/
├── config/                          # 配置文件目录
│   ├── __init__.py                 # 配置包初始化
│   ├── base.py                     # 基础配置类
│   ├── development.py              # 开发环境配置
│   ├── production.py               # 生产环境配置
│   └── testing.py                  # 测试环境配置
├── db/                             # 数据库相关
│   ├── __init__.py                 # 数据库包初始化
│   ├── base.py                     # SQLAlchemy Base
│   └── database.py                 # 数据库管理器
├── models/                         # 数据模型
│   ├── __init__.py                 # 模型包初始化
│   ├── stock_basic.py              # 股票基本信息表
│   ├── stock_daily.py              # 股票日线数据表
│   ├── stock_technical.py          # 股票技术指标表
│   ├── stock_minute.py             # 股票分钟数据表
│   ├── watch_stock.py              # 关注股票表
│   ├── position.py                 # 持仓表
│   └── trade_record.py             # 交易记录表
├── main.py                         # 主程序入口
├── requirements.txt                # 依赖包列表
└── README.md                       # 项目说明文档
```

## 安装和运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置数据库
修改配置文件中的数据库连接信息：
```python
# config/development.py
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'your_username'
DB_PASSWORD = 'your_password'
DB_NAME = 'stock_quant_dev'
```

### 3. 运行系统

系统支持通过命令行参数运行不同功能，使用方法如下：

#### 数据库操作命令
```bash
# 初始化数据库表
python3 src/main.py db init

# 测试数据库连接
python3 src/main.py db test

# 列出数据库中的股票
python3 src/main.py db list
```

#### 数据获取命令
```bash
# 拉取股票列表
python3 src/main.py data stocks

# 拉取历史数据（默认10只股票）
python3 src/main.py data history

# 拉取指定批次大小和数量的股票历史数据
python3 src/main.py data history --batch-size 10 --count 50

# 指定起始索引拉取股票历史数据
python3 src/main.py data history --start-index 100 --count 20

# 拉取历史数据前清空历史数据表
python3 src/main.py data history --truncate

# 完整参数示例
python3 src/main.py data history --batch-size 5 --count 30 --start-index 50 --truncate

# 计算指定股票的技术指标
python3 src/main.py data technical --symbol 600000

# 计算部分股票的技术指标
python3 src/main.py data technical --start-index 0 --count 10
```

#### 指定运行环境
可以通过`--env`参数指定运行环境：
```bash
# 开发环境（默认）
python3 src/main.py db init

# 生产环境
python3 src/main.py db init --env production

# 测试环境
python3 src/main.py db init --env testing
```

#### 查看帮助信息
```bash
# 查看所有可用命令
python3 src/main.py --help

# 查看特定命令的帮助
python3 src/main.py db --help
python3 src/main.py data --help
```

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| STOCK_QUANT_ENV | 运行环境 | development |

## 数据库表说明

1. **stock_basic**: 股票基本信息
2. **stock_daily**: 股票日线数据
3. **stock_technical**: 股票技术指标
4. **stock_minute**: 股票分钟数据
5. **watch_stocks**: 关注股票列表
6. **positions**: 持仓信息
7. **trade_records**: 交易记录

## 注意事项

1. 请确保MySQL服务正常运行
2. 首次运行会自动创建数据库表
3. 数据获取受网络环境和数据源限制
4. 生产环境请配置合适的数据库连接池参数
5. 建议使用虚拟环境运行项目

## 许可证

本项目采用 Apache 2.0 许可证开源，您可以在遵守许可证条款的前提下自由使用、修改和分发本项目的代码。

详细信息请参阅 [LICENSE](LICENSE) 文件。

