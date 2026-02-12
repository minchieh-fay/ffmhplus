#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
配置管理模块
负责加载和管理应用配置
"""

import os
import json
from typing import Dict, Any
from .logger import get_logger

logger = get_logger(__name__)


DEFAULT_CONFIG = {
    "app_name": "FFMH Plus",
    "version": "2.0.0",
    "server": {
        "host": "0.0.0.0",
        "port": 5000,
        "debug": False
    },
    "game": {
        "window_title": "梦幻西游",
        "screenshot_interval": 0.5,
        "action_delay": 0.3
    },
    "image": {
        "template_dir": "img",
        "match_threshold": 0.8,
        "save_screenshots": True
    },
    "ai": {
        "enabled": False,
        "provider": "openai",
        "model": "gpt-4o",
        "max_retries": 3
    },
    "logging": {
        "level": "INFO",
        "dir": "logs"
    }
}


def load_config(config_path: str = "config/settings.json") -> Dict[str, Any]:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        dict: 配置字典
    """
    config = DEFAULT_CONFIG.copy()
    
    # 如果配置文件存在，加载并合并
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
                config = merge_config(config, user_config)
                logger.info(f"配置文件加载成功: {config_path}")
        except Exception as e:
            logger.warning(f"配置文件加载失败，使用默认配置: {e}")
    else:
        logger.info("配置文件不存在，使用默认配置")
        # 创建默认配置文件
        save_config(config, config_path)
    
    return config


def save_config(config: Dict[str, Any], config_path: str = "config/settings.json"):
    """
    保存配置到文件
    
    Args:
        config: 配置字典
        config_path: 配置文件路径
    """
    try:
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        logger.info(f"配置文件保存成功: {config_path}")
    except Exception as e:
        logger.error(f"配置文件保存失败: {e}")


def merge_config(base: Dict, update: Dict) -> Dict:
    """
    递归合并配置字典
    
    Args:
        base: 基础配置
        update: 更新配置
        
    Returns:
        dict: 合并后的配置
    """
    result = base.copy()
    
    for key, value in update.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_config(result[key], value)
        else:
            result[key] = value
    
    return result


def get_config_value(config: Dict, key_path: str, default=None):
    """
    通过点分隔的路径获取配置值
    
    Args:
        config: 配置字典
        key_path: 配置键路径，如 "server.port"
        default: 默认值
        
    Returns:
        配置值或默认值
    """
    keys = key_path.split('.')
    value = config
    
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default
    
    return value
