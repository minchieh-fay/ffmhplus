#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Flask 应用主模块
"""

from flask import Flask
from flask_cors import CORS
from .routes import register_routes
from ..utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config: dict = None):
    """
    创建 Flask 应用
    
    Args:
        config: 应用配置字典
        
    Returns:
        Flask: Flask 应用实例
    """
    app = Flask(__name__, template_folder='templates')
    
    # 启用 CORS
    CORS(app)
    
    # 加载配置
    if config:
        app.config.update(config)
    
    # 注册路由
    register_routes(app)
    
    logger.info("Flask 应用创建成功")
    
    return app
