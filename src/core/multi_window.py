#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
多窗口管理模块
负责管理多个游戏窗口的初始化、排列和协调操作
"""

import time
import threading
from typing import List, Optional, Dict, Any
from .window import WindowController
from ..utils.logger import get_logger

logger = get_logger(__name__)


class MultiWindowManager:
    """多窗口管理器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化多窗口管理器
        
        Args:
            config: 配置字典
        """
        self.config = config
        self.game_config = config.get('game', {})
        self.window_title = self.game_config.get('window_title', '梦幻西游')
        self.window_count = self.game_config.get('window_count', 2)
        self.auto_arrange = self.game_config.get('auto_arrange_windows', True)
        self.window_positions = self.game_config.get('window_positions', [])
        
        # 窗口控制器列表
        self.controllers: List[WindowController] = []
        
        # 初始化状态
        self.initialized = False
        self.init_lock = threading.Lock()
    
    def initialize(self) -> bool:
        """
        初始化所有窗口
        
        Returns:
            bool: 是否成功初始化
        """
        with self.init_lock:
            if self.initialized:
                logger.info("窗口已初始化，跳过")
                return True
            
            logger.info("=" * 60)
            logger.info(f"开始初始化 {self.window_count} 个游戏窗口...")
            logger.info("=" * 60)
            
            # 清空旧的控制器
            self.controllers.clear()
            
            # 查找所有窗口
            found_count = 0
            for i in range(self.window_count):
                controller = WindowController(self.window_title, window_index=i)
                
                if controller.find_window():
                    found_count += 1
                    self.controllers.append(controller)
                    
                    # 设置目标位置
                    if self.auto_arrange and i < len(self.window_positions):
                        pos = self.window_positions[i]
                        controller.set_target_position(
                            pos['x'], pos['y'],
                            pos['width'], pos['height']
                        )
                else:
                    logger.warning(f"未找到第 {i+1} 个窗口")
            
            if found_count == 0:
                logger.error("未找到任何游戏窗口！")
                return False
            
            logger.info(f"找到 {found_count}/{self.window_count} 个游戏窗口")
            
            # 自动排列窗口
            if self.auto_arrange:
                self.arrange_windows()
            
            self.initialized = True
            logger.info("窗口初始化完成")
            logger.info("=" * 60)
            return True
    
    def arrange_windows(self):
        """排列所有窗口到指定位置"""
        logger.info("开始排列窗口...")
        
        for i, controller in enumerate(self.controllers):
            if controller.target_position:
                success = controller.move_and_resize()
                if success:
                    logger.info(f"窗口 {i+1} 已排列")
                else:
                    logger.warning(f"窗口 {i+1} 排列失败")
                time.sleep(0.2)  # 短暂延迟，避免操作过快
        
        logger.info("窗口排列完成")
    
    def get_controller(self, index: int) -> Optional[WindowController]:
        """
        获取指定索引的窗口控制器
        
        Args:
            index: 窗口索引（0-based）
        
        Returns:
            WindowController: 窗口控制器，不存在返回 None
        """
        if 0 <= index < len(self.controllers):
            return self.controllers[index]
        return None
    
    def get_all_controllers(self) -> List[WindowController]:
        """获取所有窗口控制器"""
        return self.controllers
    
    def get_window_count(self) -> int:
        """获取实际找到的窗口数量"""
        return len(self.controllers)
    
    def refresh_windows(self) -> bool:
        """
        刷新所有窗口（重新查找）
        
        Returns:
            bool: 是否成功刷新
        """
        logger.info("刷新窗口...")
        
        success_count = 0
        for controller in self.controllers:
            if controller.find_window():
                success_count += 1
        
        logger.info(f"刷新完成: {success_count}/{len(self.controllers)} 个窗口")
        return success_count > 0
    
    def activate_all_windows(self):
        """依次激活所有窗口"""
        logger.info("激活所有窗口...")
        
        for i, controller in enumerate(self.controllers):
            controller.activate_window()
            time.sleep(0.3)
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取多窗口状态
        
        Returns:
            dict: 状态信息
        """
        windows_info = []
        for i, controller in enumerate(self.controllers):
            region = controller.get_window_region()
            windows_info.append({
                'index': i,
                'title': controller.window.title if controller.window else 'N/A',
                'found': controller.window is not None,
                'active': controller.is_window_active(),
                'position': {
                    'x': region[0] if region else 0,
                    'y': region[1] if region else 0,
                    'width': region[2] if region else 0,
                    'height': region[3] if region else 0
                } if region else None
            })
        
        return {
            'initialized': self.initialized,
            'expected_count': self.window_count,
            'found_count': len(self.controllers),
            'windows': windows_info
        }
    
    def execute_parallel(self, func, *args, **kwargs):
        """
        在所有窗口上并行执行函数（使用线程）
        
        Args:
            func: 要执行的函数，第一个参数应该是 WindowController
            *args: 其他位置参数
            **kwargs: 关键字参数
        
        Returns:
            list: 每个窗口的执行结果
        """
        threads = []
        results = [None] * len(self.controllers)
        
        def worker(index, controller):
            try:
                result = func(controller, *args, **kwargs)
                results[index] = result
            except Exception as e:
                logger.error(f"窗口 {index} 执行出错: {e}")
                results[index] = None
        
        # 创建线程
        for i, controller in enumerate(self.controllers):
            thread = threading.Thread(target=worker, args=(i, controller))
            threads.append(thread)
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        return results
    
    def execute_sequential(self, func, *args, **kwargs):
        """
        在所有窗口上顺序执行函数
        
        Args:
            func: 要执行的函数，第一个参数应该是 WindowController
            *args: 其他位置参数
            **kwargs: 关键字参数
        
        Returns:
            list: 每个窗口的执行结果
        """
        results = []
        
        for i, controller in enumerate(self.controllers):
            try:
                result = func(controller, *args, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"窗口 {i} 执行出错: {e}")
                results.append(None)
        
        return results


# 全局多窗口管理器实例
_global_manager: Optional[MultiWindowManager] = None


def get_multi_window_manager() -> Optional[MultiWindowManager]:
    """获取全局多窗口管理器实例"""
    return _global_manager


def set_multi_window_manager(manager: MultiWindowManager):
    """设置全局多窗口管理器实例"""
    global _global_manager
    _global_manager = manager


def init_multi_window_manager(config: Dict[str, Any]) -> MultiWindowManager:
    """
    初始化全局多窗口管理器
    
    Args:
        config: 配置字典
    
    Returns:
        MultiWindowManager: 多窗口管理器实例
    """
    manager = MultiWindowManager(config)
    set_multi_window_manager(manager)
    return manager
