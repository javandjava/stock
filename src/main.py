import argparse
import logging
import sys

from src.service.db_initialization_service import DbInitializationService
from src.service.stock_data_service import StockDataService
from src.service.technical_indicator_service import TechnicalIndicatorService

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def handle_db_command(args):
    """
    处理数据库相关命令
    """
    db_service = DbInitializationService()
    try:
        if args.db_command == "init":
            return db_service.create_tables()
        elif args.db_command == "test":
            return db_service.test_connection()
        elif args.db_command == "list":
            tables = db_service.get_table_list()
            if tables:
                logger.info(f"数据库中有以下表: {', '.join(tables)}")
            return len(tables) > 0
        elif args.db_command == "reset":
            return db_service.reset_database()
        else:
            logger.error(f"未知的数据库命令: {args.db_command}")
            return False
    finally:
        db_service.close()


def handle_data_command(args):
    """
    处理数据获取相关命令
    """
    stock_service = StockDataService()
    try:
        if args.data_command == "list":
            # 获取股票列表
            count = stock_service.update_all_stocks()
            logger.info(f"股票列表更新完成，共 {count} 只股票")
            return count > 0
        elif args.data_command == "history":
            # 获取股票历史数据
            if args.symbol:
                # 获取单只股票历史数据
                logger.info(f"开始更新股票 {args.symbol} 的历史数据")
                success = stock_service.update_single_stock_daily(args.symbol)
                logger.info(f"股票 {args.symbol} 历史数据更新{'成功' if success else '失败'}")
                return success
            else:
                # 获取所有股票历史数据
                logger.info("开始更新所有股票的历史数据")
                result = stock_service.update_all_stocks_daily()
                logger.info(f"所有股票历史数据更新完成，成功: {result['success']}, 失败: {result['failed']}")
                return result['success'] > 0
        else:
            logger.error(f"未知的数据命令: {args.data_command}")
            return False
    finally:
        stock_service.close()


def handle_indicator_command(args):
    """
    处理技术指标相关命令
    """
    tech_service = TechnicalIndicatorService()
    try:
        if args.indicator_command == "calculate":
            if args.symbol:
                # 计算单只股票技术指标
                logger.info(f"开始计算股票 {args.symbol} 的技术指标")
                success = tech_service.calculate_single_stock_technical(args.symbol)
                logger.info(f"股票 {args.symbol} 技术指标计算{'成功' if success else '失败'}")
                return success
            else:
                # 计算所有股票技术指标
                logger.info("开始计算所有股票的技术指标")
                result = tech_service.calculate_all_stocks_technical()
                logger.info(f"所有股票技术指标计算完成，成功: {result['success']}, 失败: {result['failed']}")
                return result['success'] > 0
        else:
            logger.error(f"未知的技术指标命令: {args.indicator_command}")
            return False
    finally:
        tech_service.close()


def main():
    """
    主函数
    """
    parser = argparse.ArgumentParser(description='股票数据分析系统')
    
    # 创建子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 数据库相关命令
    db_parser = subparsers.add_parser('db', help='数据库相关操作')
    db_parser.add_argument('db_command', choices=['init', 'test', 'list', 'reset'], help='数据库命令')
    
    # 数据获取相关命令
    data_parser = subparsers.add_parser('data', help='数据获取操作')
    data_parser.add_argument('data_command', choices=['list', 'history'], help='数据命令')
    data_parser.add_argument('--symbol', help='股票代码，不指定则操作所有股票')
    
    # 技术指标相关命令
    indicator_parser = subparsers.add_parser('indicator', help='技术指标操作')
    indicator_parser.add_argument('indicator_command', choices=['calculate'], help='技术指标命令')
    indicator_parser.add_argument('--symbol', help='股票代码，不指定则操作所有股票')
    
    # 解析参数
    args = parser.parse_args()
    
    # 根据命令调用相应的处理函数
    success = False
    if args.command == 'db':
        success = handle_db_command(args)
    elif args.command == 'data':
        success = handle_data_command(args)
    elif args.command == 'indicator':
        success = handle_indicator_command(args)
    else:
        parser.print_help()
    
    # 根据执行结果退出
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()