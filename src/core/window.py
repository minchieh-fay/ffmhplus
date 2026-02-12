#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
窗口控制模块
负责游戏窗口的查找、定位、激活和基本操作
"""

import pygetwindow as gw
import pyautogui
import threading
from typing import Optional, Tuple, Dict
from ..utils.logger import get_logger

logger = get_logger(__name__)

# 全局鼠标键盘操作锁（多窗口互斥）
_input_lock = threading.Lock()


class WindowController:
    """游戏窗口控制器"""
    
    def __init__(self, window_title: str = "梦幻西游", window_index: int = 0):
        """
        初始化窗口控制器
        
        Args:
            window_title: 游戏窗口标题（支持模糊匹配）
            window_index: 窗口索引（当有多个同名窗口时）
        """
        self.window_title = window_title
        self.window_index = window_index
        self.window: Optional[gw.Win32Window] = None
        self.window_rect: Optional[Tuple[int, int, int, int]] = None
        self.target_position: Optional[Dict] = None
        
    def find_window(self) -> bool:
        """
        查找游戏窗口
        
        Returns:
            bool: 是否找到窗口
        """
        try:
            windows = gw.getWindowsWithTitle(self.window_title)
            if windows and len(windows) > self.window_index:
                self.window = windows[self.window_index]
                self.update_window_rect()
                logger.info(f"找到游戏窗口 [{self.window_index}]: {self.window.title} at ({self.window.left}, {self.window.top})")
                return True
            else:
                logger.warning(f"未找到窗口 [{self.window_index}]: {self.window_title}")
                return False
        except Exception as e:
            logger.error(f"查找窗口失败: {e}")
            return False
    
    def update_window_rect(self):
        """更新窗口位置和大小信息"""
        if self.window:
            self.window_rect = (
                self.window.left,
                self.window.top,
                self.window.width,
                self.window.height
            )
            
    def activate_window(self) -> bool:
        """
        激活游戏窗口（置于前台）
        
        Returns:
            bool: 是否成功激活
        """
        try:
            if not self.window:
                if not self.find_window():
                    return False
            
            if self.window.isMinimized:
                self.window.restore()
            self.window.activate()
            logger.info("窗口已激活")
            return True
        except Exception as e:
            logger.error(f"激活窗口失败: {e}")
            return False
    
    def get_window_region(self) -> Optional[Tuple[int, int, int, int]]:
        """
        获取窗口区域坐标
        
        Returns:
            tuple: (left, top, width, height) 或 None
        """
        if not self.window:
            self.find_window()
        
        if self.window:
            self.update_window_rect()
            return self.window_rect
        return None
    
    def click_in_window(self, x: int, y: int, relative: bool = True):
        """
        在窗口内点击指定位置（带互斥锁）
        
        Args:
            x: X 坐标
            y: Y 坐标
            relative: 是否为相对窗口的坐标（True）或屏幕绝对坐标（False）
        """
        try:
            if relative:
                if not self.window_rect:
                    self.get_window_region()
                if self.window_rect:
                    abs_x = self.window_rect[0] + x
                    abs_y = self.window_rect[1] + y
                else:
                    logger.error("无法获取窗口位置")
                    return
            else:
                abs_x, abs_y = x, y
            
            # 使用全局锁，确保多窗口操作互斥
            with _input_lock:
                pyautogui.click(abs_x, abs_y)
                logger.debug(f"[窗口{self.window_index}] 点击位置: ({abs_x}, {abs_y})")
        except Exception as e:
            logger.error(f"点击失败: {e}")
    
    def screenshot(self, region: Optional[Tuple[int, int, int, int]] = None):
        """
        截取窗口或指定区域的屏幕截图
        
        Args:
            region: 截图区域 (left, top, width, height)，None 表示整个窗口
            
        Returns:
            PIL.Image: 截图对象
        """
        try:
            if region is None:
                region = self.get_window_region()
            
            if region:
                screenshot = pyautogui.screenshot(region=region)
                logger.debug(f"截图区域: {region}")
                return screenshot
            else:
                logger.error("无法获取截图区域")
                return None
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return None
    
    def is_window_active(self) -> bool:
        """
        检查窗口是否处于活动状态
        
        Returns:
            bool: 窗口是否活动
        """
        try:
            if not self.window:
                return False
            return self.window.isActive
        except:
            return False
    
    def set_target_position(self, x: int, y: int, width: int, height: int):
        """
        设置窗口的目标位置
        
        Args:
            x: 目标 X 坐标
            y: 目标 Y 坐标
            width: 目标宽度
            height: 目标高度
        """
        self.target_position = {
            'x': x,
            'y': y,
            'width': width,
            'height': height
        }
    
    def move_and_resize(self) -> bool:
        """
        移动并调整窗口到目标位置
        
        Returns:
            bool: 是否成功
        """
        if not self.window:
            logger.error("窗口未找到，无法移动")
            return False
        
        if not self.target_position:
            logger.warning("未设置目标位置")
            return False
        
        try:
            pos = self.target_position
            self.window.moveTo(pos['x'], pos['y'])
            self.window.resizeTo(pos['width'], pos['height'])
            self.update_window_rect()
            logger.info(f"[窗口{self.window_index}] 已移动到: ({pos['x']}, {pos['y']}) 大小: {pos['width']}x{pos['height']}")
            return True
        except Exception as e:
            logger.error(f"移动窗口失败: {e}")
            return False
    
    def get_window_index(self) -> int:
        """获取窗口索引"""
        return self.window_index
