"""
日志工具
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler


def setup_logger(
    name: str = 'cs_agent',
    log_level: str = 'INFO',
    log_dir: str = './logs',
    console_output: bool = True,
    file_output: bool = True
) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        log_level: 日志级别
        log_dir: 日志文件目录
        console_output: 是否输出到控制台
        file_output: 是否输出到文件
        
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # 清除已有处理器
    logger.handlers.clear()
    
    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台输出
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件输出
    if file_output:
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        
        # 按日期命名日志文件
        log_file = log_path / f'{name}_{datetime.now().strftime("%Y%m%d")}.log'
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


class ConversationLogger:
    """对话日志记录器"""
    
    def __init__(self, log_dir: str = './logs/conversations'):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def log_conversation(self, conversation_id: str, messages: list):
        """
        记录对话内容
        
        Args:
            conversation_id: 对话ID
            messages: 消息列表
        """
        log_file = self.log_dir / f'{conversation_id}.json'
        
        import json
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump({
                'conversation_id': conversation_id,
                'timestamp': datetime.now().isoformat(),
                'messages': messages
            }, f, ensure_ascii=False, indent=2)
    
    def log_inspection(self, inspection_result):
        """
        记录质检结果
        
        Args:
            inspection_result: 质检结果对象
        """
        log_file = self.log_dir / 'inspections' / f'{datetime.now().strftime("%Y%m")}.jsonl'
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        import json
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps({
                'conversation_id': inspection_result.conversation_id,
                'timestamp': inspection_result.timestamp.isoformat(),
                'score': inspection_result.score,
                'issues': inspection_result.issues,
                'suggestions': inspection_result.suggestions
            }, ensure_ascii=False) + '\n')
