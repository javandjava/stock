# main.py
import os
import logging
import argparse
from config import get_config
from db.database import DatabaseManager
from models.stock_basic import StockBasic
from models.stock_daily import StockDaily
from stock_quant import StockQuantSystem

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """
    主函数，通过命令行参数控制不同功能的执行
    """
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='股票量化系统命令行工具')
    
    # 添加子命令
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 数据库相关命令
    db_parser = subparsers.add_parser('db', help='数据库操作')
    db_parser.add_argument('action', choices=['init', 'test', 'list'], help='数据库操作: init(初始化表), test(测试连接), list(列出股票)')
    
    # 数据获取命令
    data_parser = subparsers.add_parser('data', help='数据获取操作')
    data_parser.add_argument('action', choices=['stocks', 'history','technical'], help='数据获取操作: stocks(拉取股票列表), history(拉取历史数据), technical(计算技术指标)')
    data_parser.add_argument('--symbol', type=str, help='指定股票代码，仅对technical操作有效')
    data_parser.add_argument('--batch-size', type=int, default=10, help='每批次处理股票数量，仅对history操作有效')
    data_parser.add_argument('--count', type=int, default=10, help='处理股票总数量限制，仅对history操作有效')
    data_parser.add_argument('--start-index', type=int, default=0, help='起始股票索引位置，仅对history操作有效')
    data_parser.add_argument('--truncate', action='store_true', help='拉取历史数据前是否清空表，仅对history操作有效')
    
    # 通用参数
    parser.add_argument('--env', default='development', help='运行环境: development, production, testing')
    
    # 解析参数
    args = parser.parse_args()
    
    # 获取环境配置
    config = get_config(args.env)
    logger.info(f"启动股票量化系统 - 环境: {config.ENV}")
    
    # 根据命令执行不同功能
    if args.command == 'db':
        handle_db_command(args, config)
    elif args.command == 'data':
        handle_data_command(args, config)
    else:
        parser.print_help()

def handle_db_command(args, config):
    """
    处理数据库相关命令
    
    Args:
        args: 命令行参数
        config: 配置对象
    """
    db_manager = DatabaseManager(config)
    
    if args.action == 'init':
        logger.info("开始创建数据库表...")
        db_manager.create_tables()
        logger.info("数据库表创建完成")
    
    elif args.action == 'test':
        logger.info("测试数据库连接...")
        if db_manager.test_connection():
            logger.info("数据库连接成功")
        else:
            logger.error("数据库连接失败")
    
    elif args.action == 'list':
        session = db_manager.get_session()
        try:
            stocks = session.query(StockBasic).all()
            logger.info(f"数据库中共有 {len(stocks)} 只股票")
            
            # 显示前5只股票信息
            for stock in stocks[:5]:
                logger.info(f"股票: {stock.symbol} - {stock.name} - {stock.exchange}")
                
        except Exception as e:
            logger.error(f"查询股票列表失败: {e}")
        finally:
            session.close()




def handle_data_command(args, config):
    """
    处理数据获取相关命令
    
    Args:
        args: 命令行参数
        config: 配置对象
    """
    sqs = StockQuantSystem(config)
    
    if args.action == 'stocks':
        logger.info("开始拉取股票列表...")
        sqs.update_all_stocks()
        logger.info("股票列表拉取完成")
    
    elif args.action == 'history':
        logger.info(f"开始拉取历史数据，批量大小: {args.batch_size}, 限制数量: {args.count}, 起始索引: {args.start_index}")
        
        # 如果指定了truncate参数，先清空表
        if args.truncate:
            db = DatabaseManager(config)
            logger.info("清空历史数据表...")
            db.truncate_table(StockDaily)
        
        sqs.get_all_stocks_full_history(batch_size=args.batch_size, start_index=args.start_index, count=args.count)
        logger.info("历史数据拉取完成")
        
    elif args.action == 'technical':
        if args.symbol:
            # 计算指定股票的技术指标
            logger.info(f"开始计算股票 {args.symbol} 的技术指标...")
            success = sqs.calculate_stock_technical(args.symbol)
            if success:
                logger.info(f"股票 {args.symbol} 技术指标计算完成")
            else:
                logger.error(f"股票 {args.symbol} 技术指标计算失败")
        else:
            # 计算所有股票的技术指标
            logger.info(f"开始计算所有股票的技术指标，起始索引: {args.start_index}，限制数量: {args.count}")
            result = sqs.calculate_all_stocks_technical(start_index=args.start_index, count=args.count)
            logger.info(f"技术指标计算完成，总计: {result['total']}，成功: {result['success']}，失败: {result['failed']}")

if __name__ == "__main__":
    main()