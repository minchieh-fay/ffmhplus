#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
日志工具模块
提供统一的日志记录功能
"""

import os
import sys
from loguru import logger


def setup_logger(log_dir: str = "logs", log_level: str = "INFO"):
    """
    设置日志系统
    
    Args:
        log_dir: 日志文件目录
        log_level: 日志级别
    """
    # 创建日志目录
    os.makedirs(log_dir, exist_ok=True)
    
    # 移除默认的 handler
    logger.remove()
    
    # 添加控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True
    )
    
    # 添加文件输出 - 所有日志
    logger.add(
        os.path.join(log_dir, "ffmh_{time:YYYY-MM-DD}.log"),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="00:00",  # 每天午夜轮转
        retention="30 days",  # 保留30天
        encoding="utf-8"
    )
    
    # 添加错误日志文件
    logger.add(
        os.path.join(log_dir, "error_{time:YYYY-MM-DD}.log"),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR",
        rotation="00:00",
        retention="30 days",
        encoding="utf-8"
    )
    
    return logger


def get_logger(name: str = None):
    """
    获取日志记录器
    
    Args:
        name: 模块名称
        
    Returns:
        logger: 日志记录器实例
    """
    if name:
        return logger.bind(name=name)
    return logger
