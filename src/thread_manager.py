import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

# 初始化日志
logger = logging.getLogger(__name__)

class ThreadPoolManager:
    """线程池管理器"""

    def __init__(self, max_workers=10):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

    def submit_task(self, func, *args, **kwargs):
        """提交任务到线程池"""
        return self.executor.submit(func, *args, **kwargs)

    def wait_completion(self, futures, total_tasks=None):
        """等待所有任务完成并显示进度
        
        Args:
            futures: 任务的future对象列表
            total_tasks: 总任务数，用于显示进度
        """
        completed_count = 0
        for future in as_completed(futures):
            try:
                future.result()
                completed_count += 1
                if total_tasks:
                    progress = (completed_count / total_tasks) * 100
                    logger.info(f"任务进度: {completed_count}/{total_tasks} ({progress:.1f}%)")
            except Exception as e:
                logger.error(f"任务执行失败: {e}")

    def shutdown(self):
        """关闭线程池"""
        self.executor.shutdown(wait=True)