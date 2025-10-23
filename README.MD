# 股票量化交易系统

## 项目介绍

这是一个基于Python的股票量化交易系统，使用AkShare获取股票数据，SQLAlchemy操作MySQL数据库，支持多线程数据处理和技术指标计算。系统采用三层架构设计：数据访问层(Repository)、业务逻辑层(Service)和表现层(Command Line)。

## 技术栈

- **Python**: 3.9.4
- **数据库**: MySQL 8.3.0
- **ORM**: SQLAlchemy 2.0.25
- **数据源**: AkShare 1.10.16
- **数据处理**: Pandas 2.1.4, NumPy 1.26.3
- **多线程**: ThreadPoolExecutor
- **数据可视化**: Matplotlib 3.8.2

## 目录结构

```
stock/
├── src/
│   ├── config/                          # 配置文件目录
│   │   ├── __init__.py                 # 配置包初始化
│   │   ├── base.py                     # 基础配置类
│   │   ├── development.py              # 开发环境配置
│   │   ├── production.py               # 生产环境配置
│   │   └── testing.py                  # 测试环境配置
│   ├── db/                             # 数据库相关
│   │   ├── __init__.py                 # 数据库包初始化
│   │   ├── base.py                     # SQLAlchemy Base
│   │   └── database.py                 # 数据库管理器
│   ├── models/                         # 数据模型
│   │   ├── __init__.py                 # 模型包初始化
│   │   ├── stock_basic.py              # 股票基本信息表
│   │   ├── stock_daily.py              # 股票日线数据表
│   │   ├── stock_technical.py          # 股票技术指标表
│   │   ├── stock_minute.py             # 股票分钟数据表
│   │   ├── watch_stock.py              # 关注股票表
│   │   ├── position.py                 # 持仓表
│   │   ├── trade_record.py             # 交易记录表
│   │   └── stock_history_success.py    # 股票历史数据更新记录表
│   ├── repositories/                   # 数据访问层
│   │   ├── __init__.py                 # 仓库包初始化
│   │   ├── repository_manager.py       # 仓库管理器
│   │   ├── stock_basic_repository.py   # 股票基本信息仓库
│   │   ├── stock_daily_repository.py   # 股票日线数据仓库
│   │   ├── stock_technical_repository.py # 股票技术指标仓库
│   │   └── ...                         # 其他数据仓库
│   ├── service/                        # 业务逻辑层
│   │   ├── __init__.py                 # 服务包初始化
│   │   ├── db_initialization_service.py # 数据库初始化服务
│   │   ├── stock_data_service.py       # 股票数据服务
│   │   └── technical_indicator_service.py # 技术指标服务
│   ├── utils/                          # 工具类
│   │   ├── __init__.py                 # 工具包初始化
│   │   └── file_util.py                # 文件处理工具
│   ├── main.py                         # 主程序入口
│   ├── stock_quant.py                  # 股票量化核心类
│   ├── technical_analyzer.py           # 技术指标分析器
│   └── thread_manager.py               # 线程管理器
├── requirements.txt                    # 依赖包列表
├── LICENSE                             # 许可证文件
└── README.md                           # 项目说明文档
```

## 安装和运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置数据库
修改配置文件中的数据库连接信息：
```python
# src/config/development.py
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_NAME = 'stock'
```

### 3. 运行系统

系统支持通过命令行参数运行不同功能，使用方法如下：

#### 数据库操作命令
```bash
# 初始化数据库表
python3 src/main.py db init

# 测试数据库连接
python3 src/main.py db test

# 列出数据库中的表
python3 src/main.py db list

# 重置数据库（删除所有表并重新创建）
python3 src/main.py db reset
```

#### 数据获取命令
```bash
# 更新股票列表
python3 src/main.py data list

# 更新所有股票历史数据
python3 src/main.py data history

# 更新指定股票的历史数据
python3 src/main.py data history --symbol 600000
```

#### 技术指标命令
```bash
# 计算所有股票的技术指标
python3 src/main.py indicator calculate

# 计算指定股票的技术指标
python3 src/main.py indicator calculate --symbol 600000
```

#### 查看帮助信息
```bash
# 查看所有可用命令
python3 src/main.py --help

# 查看特定命令的帮助
python3 src/main.py db --help
python3 src/main.py data --help
python3 src/main.py indicator --help
```

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| STOCK_QUANT_ENV | 运行环境 | development |

## 数据库表说明

### 1. stock_basic - 股票基本信息表
**用途**：存储股票的基本信息，如股票代码、名称、所属行业等

**主要字段**：
- `symbol`: 股票代码（主键）
- `name`: 股票名称
- `exchange`: 交易所（SH/SZ）
- `industry`: 所属行业
- `area`: 地区
- `market`: 市场类型（主板/创业板/科创板等）
- `list_date`: 上市日期
- `fullname`: 公司全名
- `status`: 股票状态（上市/退市）
- `update_time`: 更新时间

### 2. stock_daily - 股票日线数据表
**用途**：存储股票的日线交易数据，如开盘价、收盘价、成交量等

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `trade_date`: 交易日期
- `open`: 开盘价
- `close`: 收盘价
- `high`: 最高价
- `low`: 最低价
- `volume`: 成交量
- `amount`: 成交额
- `pre_close`: 前收盘价
- `pct_chg`: 涨跌幅
- `update_time`: 更新时间

### 3. stock_technical - 股票技术指标表
**用途**：存储计算出的各种股票技术指标值

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `trade_date`: 交易日期
- `ma5`: 5日均线值
- `ma10`: 10日均线值
- `ma20`: 20日均线值
- `ma60`: 60日均线值
- `macd`: MACD指标值
- `macd_diff`: MACD差离值
- `macd_dea`: MACD讯号线
- `kdj_k`: KDJ指标K值
- `kdj_d`: KDJ指标D值
- `kdj_j`: KDJ指标J值
- `rsi_6`: 6日RSI值
- `rsi_12`: 12日RSI值
- `rsi_24`: 24日RSI值
- `boll_upper`: 布林带上轨
- `boll_mid`: 布林带中轨
- `boll_lower`: 布林带下轨
- `update_time`: 更新时间

### 4. stock_minute - 股票分钟数据表
**用途**：存储股票的分钟级别交易数据（预留）

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `trade_time`: 交易时间
- `open`: 开盘价
- `close`: 收盘价
- `high`: 最高价
- `low`: 最低价
- `volume`: 成交量
- `amount`: 成交额

### 5. watch_stock - 关注股票表
**用途**：存储用户关注的股票列表（预留）

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `user_id`: 用户ID
- `watch_date`: 关注日期
- `remark`: 备注信息

### 6. position - 持仓表
**用途**：存储模拟交易的持仓信息（预留）

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `user_id`: 用户ID
- `quantity`: 持仓数量
- `avg_cost`: 平均成本价
- `current_price`: 当前价格
- `position_value`: 持仓市值
- `profit_loss`: 盈亏金额

### 7. trade_record - 交易记录表
**用途**：存储模拟交易的交易记录（预留）

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `user_id`: 用户ID
- `trade_type`: 交易类型（买入/卖出）
- `quantity`: 交易数量
- `price`: 交易价格
- `amount`: 交易金额
- `trade_time`: 交易时间
- `status`: 交易状态

### 8. stock_history_success - 历史数据更新记录表
**用途**：记录已成功更新历史数据的股票信息

**主要字段**：
- `id`: 自增主键
- `symbol`: 股票代码
- `max_date`: 最新更新日期
- `update_time`: 更新时间

## 接口使用
### AKShare
1. 获取上交所股票：stock_info_sh_name_code
2. 获取深交所股票：stock_info_sz_name_code
3. 获取历史股票数据：stock_zh_a_hist(symbol="000001", period="daily", start_date="20170301", end_date='20240528', adjust="hfq")

## 注意事项

1. 请确保MySQL服务正常运行
2. 首次运行需执行数据库初始化命令
3. 数据获取受网络环境和AkShare接口限制
4. 建议在非交易时段更新数据
5. 大批量数据更新时可能需要较长时间
6. 定期清理过期数据以保持系统性能

## 许可证

本项目采用 Apache 2.0 许可证开源，您可以在遵守许可证条款的前提下自由使用、修改和分发本项目的代码。

详细信息请参阅 [LICENSE](LICENSE) 文件。

