#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
日常任务管理模块
负责游戏日常任务的自动化执行
"""

import time
from typing import List, Callable, Optional
from ..core import WindowController, ImageRecognizer, AIAssistant
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Task:
    """任务基类"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.status = "pending"  # pending, running, completed, failed
        self.error_message = ""
    
    def execute(self, context: dict) -> bool:
        """
        执行任务
        
        Args:
            context: 任务执行上下文
            
        Returns:
            bool: 是否执行成功
        """
        raise NotImplementedError("子类必须实现 execute 方法")
    
    def on_success(self):
        """任务成功回调"""
        self.status = "completed"
        logger.info(f"任务完成: {self.name}")
    
    def on_failure(self, error: str):
        """任务失败回调"""
        self.status = "failed"
        self.error_message = error
        logger.error(f"任务失败: {self.name} - {error}")


class DailyTaskManager:
    """日常任务管理器"""
    
    def __init__(
        self,
        window_controller: WindowController,
        image_recognizer: ImageRecognizer,
        ai_assistant: Optional[AIAssistant] = None
    ):
        """
        初始化任务管理器
        
        Args:
            window_controller: 窗口控制器
            image_recognizer: 图像识别器
            ai_assistant: AI 助手（可选）
        """
        self.window = window_controller
        self.image = image_recognizer
        self.ai = ai_assistant
        self.tasks: List[Task] = []
        self.is_running = False
    
    def add_task(self, task: Task):
        """添加任务"""
        self.tasks.append(task)
        logger.info(f"添加任务: {task.name}")
    
    def clear_tasks(self):
        """清空任务列表"""
        self.tasks.clear()
        logger.info("任务列表已清空")
    
    def run_tasks(self) -> dict:
        """
        执行所有任务
        
        Returns:
            dict: 执行结果统计
        """
        if self.is_running:
            logger.warning("任务正在执行中")
            return {"status": "running"}
        
        self.is_running = True
        logger.info(f"开始执行任务，共 {len(self.tasks)} 个")
        
        results = {
            "total": len(self.tasks),
            "completed": 0,
            "failed": 0,
            "tasks": []
        }
        
        try:
            # 确保游戏窗口激活
            if not self.window.activate_window():
                logger.error("无法激活游戏窗口")
                return {"status": "error", "message": "无法激活游戏窗口"}
            
            # 执行每个任务
            for task in self.tasks:
                logger.info(f"执行任务: {task.name}")
                task.status = "running"
                
                try:
                    context = {
                        "window": self.window,
                        "image": self.image,
                        "ai": self.ai
                    }
                    
                    success = task.execute(context)
                    
                    if success:
                        task.on_success()
                        results["completed"] += 1
                    else:
                        task.on_failure("任务执行返回失败")
                        results["failed"] += 1
                    
                except Exception as e:
                    task.on_failure(str(e))
                    results["failed"] += 1
                    logger.error(f"任务执行异常: {task.name} - {e}")
                
                results["tasks"].append({
                    "name": task.name,
                    "status": task.status,
                    "error": task.error_message
                })
                
                # 任务间延迟
                time.sleep(1)
            
            logger.info(f"任务执行完成: 成功 {results['completed']}, 失败 {results['failed']}")
            
        finally:
            self.is_running = False
        
        return results
    
    def handle_popup(self) -> bool:
        """
        处理弹窗遮挡
        
        Returns:
            bool: 是否成功处理弹窗
        """
        logger.info("尝试处理弹窗")
        
        # 截取当前屏幕
        screenshot = self.window.screenshot()
        if not screenshot:
            return False
        
        # 1. 尝试使用已知的关闭按钮图片
        cancel_buttons = ["close.png", "cancel.png", "x_button.png"]
        
        for button_name in cancel_buttons:
            result = self.image.find_image(screenshot, button_name, subdir="cancel")
            if result:
                x, y, w, h = result
                # 点击关闭按钮中心
                self.window.click_in_window(x + w // 2, y + h // 2)
                logger.info(f"使用已知按钮关闭弹窗: {button_name}")
                time.sleep(0.5)
                return True
        
        # 2. 如果已知按钮都失败，使用 AI 识别
        if self.ai:
            logger.info("使用 AI 识别弹窗关闭按钮")
            ai_result = self.ai.identify_close_button(screenshot)
            
            if ai_result and ai_result.get("found"):
                pos = ai_result.get("position", {})
                x = pos.get("x", 0)
                y = pos.get("y", 0)
                w = pos.get("width", 0)
                h = pos.get("height", 0)
                
                # 点击识别到的按钮
                self.window.click_in_window(x + w // 2, y + h // 2)
                
                # 保存新识别的关闭按钮图片
                button_img = screenshot.crop((x, y, x + w, y + h))
                import hashlib
                import time as time_module
                button_hash = hashlib.md5(str(time_module.time()).encode()).hexdigest()[:8]
                self.image.save_template(button_img, f"close_{button_hash}.png", subdir="cancel")
                
                logger.info("AI 识别并保存新的关闭按钮")
                time.sleep(0.5)
                return True
        
        logger.warning("无法处理弹窗")
        return False
    
    def find_and_click(self, template_name: str, max_retries: int = 3) -> bool:
        """
        查找并点击指定图片
        
        Args:
            template_name: 模板图片名称
            max_retries: 最大重试次数
            
        Returns:
            bool: 是否成功点击
        """
        for attempt in range(max_retries):
            screenshot = self.window.screenshot()
            if not screenshot:
                continue
            
            result = self.image.find_image(screenshot, template_name)
            
            if result:
                x, y, w, h = result
                self.window.click_in_window(x + w // 2, y + h // 2)
                logger.info(f"点击图片: {template_name}")
                return True
            else:
                # 可能被弹窗遮挡，尝试处理弹窗
                logger.warning(f"未找到图片: {template_name}，尝试处理弹窗")
                self.handle_popup()
                time.sleep(0.5)
        
        logger.error(f"多次尝试后仍未找到图片: {template_name}")
        return False
