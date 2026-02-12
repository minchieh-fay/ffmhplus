"""
核心功能模块
包含窗口控制、图像识别、AI辅助等核心功能
"""

from .window import WindowController
from .image import ImageRecognizer
from .ai import AIAssistant
from .multi_window import MultiWindowManager, init_multi_window_manager, get_multi_window_manager

__all__ = [
    'WindowController',
    'ImageRecognizer', 
    'AIAssistant',
    'MultiWindowManager',
    'init_multi_window_manager',
    'get_multi_window_manager'
]
