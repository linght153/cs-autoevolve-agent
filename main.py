"""
智能客服质检与知识库自进化 Agent - 主入口
"""
import asyncio
import argparse
import yaml
from pathlib import Path

from src.core.agent import CustomerServiceAgent
from src.api.server import run_server
from src.utils.logger import setup_logger


def load_config(config_path: str = "config/default.yaml") -> dict:
    """加载配置文件"""
    config_file = Path(config_path)
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    return config


async def run_agent_mode(config: dict):
    """运行Agent模式"""
    logger = setup_logger('main')
    logger.info("启动智能客服质检 Agent...")
    
    # 创建Agent实例
    agent_config = {
        **config.get('quality', {}),
        **config.get('evolution', {}),
        'kb_update_interval': config.get('evolution', {}).get('kb_update_interval', 3600),
        'evolution_interval': config.get('evolution', {}).get('evolution_interval', 86400)
    }
    
    agent = CustomerServiceAgent(agent_config)
    
    try:
        # 启动Agent
        await agent.start()
    except KeyboardInterrupt:
        logger.info("接收到停止信号，正在关闭...")
        await agent.stop()
    except Exception as e:
        logger.error(f"Agent运行出错: {e}")
        await agent.stop()


def run_api_mode(config: dict):
    """运行API服务器模式"""
    api_config = config.get('api', {})
    host = api_config.get('host', '0.0.0.0')
    port = api_config.get('port', 8000)
    
    # 合并配置
    agent_config = {
        **config.get('quality', {}),
        **config.get('evolution', {}),
        **config.get('knowledge_base', {})
    }
    
    print(f"启动API服务器: http://{host}:{port}")
    print(f"API文档: http://{host}:{port}/docs")
    
    run_server(agent_config, host=host, port=port)


def run_web_mode(config: dict):
    """运行Web仪表盘模式"""
    import subprocess
    import sys
    
    web_config = config.get('web', {})
    port = web_config.get('port', 8501)
    
    print(f"启动Web仪表盘: http://localhost:{port}")
    
    # 使用streamlit运行
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "src/web/dashboard.py",
        "--server.port", str(port),
        "--server.address", "0.0.0.0"
    ])


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="智能客服质检与知识库自进化 Agent"
    )
    
    parser.add_argument(
        '--mode', '-m',
        choices=['agent', 'api', 'web', 'all'],
        default='api',
        help='运行模式: agent=仅运行Agent, api=API服务器, web=Web仪表盘, all=全部'
    )
    
    parser.add_argument(
        '--config', '-c',
        default='config/default.yaml',
        help='配置文件路径'
    )
    
    args = parser.parse_args()
    
    # 加载配置
    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        print(f"错误: {e}")
        return
    
    # 根据模式运行
    if args.mode == 'agent':
        asyncio.run(run_agent_mode(config))
    elif args.mode == 'api':
        run_api_mode(config)
    elif args.mode == 'web':
        run_web_mode(config)
    elif args.mode == 'all':
        # 同时运行API和Web
        import multiprocessing
        
        api_process = multiprocessing.Process(target=run_api_mode, args=(config,))
        web_process = multiprocessing.Process(target=run_web_mode, args=(config,))
        
        api_process.start()
        web_process.start()
        
        try:
            api_process.join()
            web_process.join()
        except KeyboardInterrupt:
            print("\n正在关闭所有服务...")
            api_process.terminate()
            web_process.terminate()


if __name__ == "__main__":
    main()
