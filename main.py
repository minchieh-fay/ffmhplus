#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FFMH Plus - 梦幻西游手游自动化助手
主程序入口
"""

import sys
import os
import threading

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.web.app import create_app
from src.utils.logger import setup_logger
from src.utils.config import load_config
from src.core import init_multi_window_manager


def init_windows_async(config, logger):
    """
    异步初始化窗口（避免阻塞 Flask 启动）
    
    Args:
        config: 配置字典
        logger: 日志记录器
    """
    import time
    # 等待 Flask 启动完成
    time.sleep(2)
    
    try:
        logger.info("开始初始化游戏窗口...")
        manager = init_multi_window_manager(config)
        
        # 初始化窗口
        success = manager.initialize()
        
        if success:
            logger.info(f"✓ 成功初始化 {manager.get_window_count()} 个游戏窗口")
            
            # 显示窗口状态
            status = manager.get_status()
            for window_info in status['windows']:
                pos = window_info.get('position')
                if pos:
                    logger.info(
                        f"  窗口 {window_info['index']+1}: "
                        f"{window_info['title']} at ({pos['x']}, {pos['y']}) "
                        f"size: {pos['width']}x{pos['height']}"
                    )
        else:
            logger.warning("窗口初始化失败，请检查游戏是否已启动")
            logger.info("你可以稍后在 Web 界面手动初始化窗口")
    
    except Exception as e:
        logger.error(f"窗口初始化出错: {e}", exc_info=True)


def main():
    """主函数"""
    # 初始化日志
    logger = setup_logger()
    logger.info("=" * 60)
    logger.info("FFMH Plus 启动中...")
    logger.info("=" * 60)
    
    try:
        # 加载配置
        config = load_config()
        logger.info(f"配置加载成功: {config.get('app_name', 'FFMH Plus')}")
        
        # 创建 Flask 应用
        app = create_app(config)
        
        # 获取服务器配置
        host = config.get('server', {}).get('host', '0.0.0.0')
        port = config.get('server', {}).get('port', 5000)
        debug = config.get('server', {}).get('debug', False)
        
        logger.info(f"Web 服务启动: http://{host}:{port}")
        logger.info("按 Ctrl+C 停止服务")
        
        # 在后台线程中初始化窗口（不阻塞 Flask 启动）
        init_thread = threading.Thread(
            target=init_windows_async,
            args=(config, logger),
            daemon=True
        )
        init_thread.start()
        
        # 启动 Flask 应用
        app.run(host=host, port=port, debug=debug, use_reloader=False)
        
    except KeyboardInterrupt:
        logger.info("\n用户中断，程序退出")
    except Exception as e:
        logger.error(f"程序运行出错: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
