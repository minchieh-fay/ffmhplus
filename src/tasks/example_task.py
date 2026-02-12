#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
示例任务模块
展示如何编写自定义任务
"""

import time
from .daily import Task
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ExampleTask(Task):
    """
    示例任务：演示基本的任务编写方法
    
    这个任务会：
    1. 查找并点击菜单按钮
    2. 等待界面加载
    3. 查找并点击确认按钮
    """
    
    def __init__(self):
        super().__init__(
            name="示例任务",
            description="这是一个示例任务，展示如何编写自定义任务"
        )
    
    def execute(self, context: dict) -> bool:
        """
        执行任务
        
        Args:
            context: 任务执行上下文，包含：
                - window: WindowController 窗口控制器
                - image: ImageRecognizer 图像识别器
                - ai: AIAssistant AI 助手（可能为 None）
        
        Returns:
            bool: 任务是否成功执行
        """
        window = context['window']
        image = context['image']
        ai = context.get('ai')
        
        try:
            # 步骤 1: 截取当前屏幕
            logger.info("步骤 1: 截取屏幕")
            screenshot = window.screenshot()
            if not screenshot:
                logger.error("截图失败")
                return False
            
            # 步骤 2: 查找菜单按钮
            logger.info("步骤 2: 查找菜单按钮")
            menu_result = image.find_image(
                screenshot,
                "menu.png",
                subdir="templates",
                threshold=0.8
            )
            
            if menu_result:
                x, y, w, h = menu_result
                # 点击按钮中心位置
                click_x = x + w // 2
                click_y = y + h // 2
                window.click_in_window(click_x, click_y)
                logger.info(f"点击菜单按钮: ({click_x}, {click_y})")
                
                # 等待界面加载
                time.sleep(1)
            else:
                logger.warning("未找到菜单按钮")
                # 可以选择返回 False 或继续执行
                return False
            
            # 步骤 3: 重新截图（界面已变化）
            logger.info("步骤 3: 重新截图")
            screenshot = window.screenshot()
            if not screenshot:
                return False
            
            # 步骤 4: 查找确认按钮
            logger.info("步骤 4: 查找确认按钮")
            confirm_result = image.find_image(
                screenshot,
                "confirm.png",
                subdir="templates",
                threshold=0.8
            )
            
            if confirm_result:
                x, y, w, h = confirm_result
                click_x = x + w // 2
                click_y = y + h // 2
                window.click_in_window(click_x, click_y)
                logger.info(f"点击确认按钮: ({click_x}, {click_y})")
                time.sleep(0.5)
            else:
                logger.warning("未找到确认按钮")
            
            # 任务成功完成
            logger.info("示例任务执行完成")
            return True
            
        except Exception as e:
            logger.error(f"任务执行出错: {e}", exc_info=True)
            return False


class LoopTask(Task):
    """
    循环任务示例：重复执行某个操作
    """
    
    def __init__(self, loop_count: int = 5):
        super().__init__(
            name=f"循环任务 (x{loop_count})",
            description=f"重复执行 {loop_count} 次"
        )
        self.loop_count = loop_count
    
    def execute(self, context: dict) -> bool:
        window = context['window']
        image = context['image']
        
        success_count = 0
        
        for i in range(self.loop_count):
            logger.info(f"执行第 {i+1}/{self.loop_count} 次")
            
            try:
                screenshot = window.screenshot()
                if not screenshot:
                    continue
                
                # 查找并点击目标
                result = image.find_image(screenshot, "target.png")
                if result:
                    x, y, w, h = result
                    window.click_in_window(x + w//2, y + h//2)
                    success_count += 1
                    logger.info(f"第 {i+1} 次点击成功")
                
                # 每次操作间隔
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"第 {i+1} 次执行失败: {e}")
        
        logger.info(f"循环任务完成: 成功 {success_count}/{self.loop_count}")
        return success_count > 0


class ConditionalTask(Task):
    """
    条件任务示例：根据不同情况执行不同操作
    """
    
    def __init__(self):
        super().__init__(
            name="条件任务",
            description="根据界面状态执行不同操作"
        )
    
    def execute(self, context: dict) -> bool:
        window = context['window']
        image = context['image']
        
        try:
            screenshot = window.screenshot()
            if not screenshot:
                return False
            
            # 检查多个可能的界面状态
            states = [
                ("main_menu.png", self.handle_main_menu),
                ("battle.png", self.handle_battle),
                ("reward.png", self.handle_reward),
            ]
            
            for template_name, handler in states:
                result = image.find_image(screenshot, template_name)
                if result:
                    logger.info(f"检测到状态: {template_name}")
                    return handler(context, result)
            
            logger.warning("未识别的界面状态")
            return False
            
        except Exception as e:
            logger.error(f"条件任务执行出错: {e}")
            return False
    
    def handle_main_menu(self, context: dict, position: tuple) -> bool:
        """处理主菜单界面"""
        logger.info("处理主菜单")
        window = context['window']
        x, y, w, h = position
        window.click_in_window(x + w//2, y + h//2)
        return True
    
    def handle_battle(self, context: dict, position: tuple) -> bool:
        """处理战斗界面"""
        logger.info("处理战斗界面")
        # 战斗相关操作
        return True
    
    def handle_reward(self, context: dict, position: tuple) -> bool:
        """处理奖励界面"""
        logger.info("处理奖励界面")
        window = context['window']
        x, y, w, h = position
        window.click_in_window(x + w//2, y + h//2)
        return True


class SmartTask(Task):
    """
    智能任务示例：结合 AI 辅助的任务
    """
    
    def __init__(self):
        super().__init__(
            name="智能任务",
            description="使用 AI 辅助识别和决策"
        )
    
    def execute(self, context: dict) -> bool:
        window = context['window']
        image = context['image']
        ai = context.get('ai')
        
        if not ai:
            logger.warning("AI 助手未启用，使用普通模式")
            return self.execute_normal_mode(context)
        
        try:
            screenshot = window.screenshot()
            if not screenshot:
                return False
            
            # 尝试常规识别
            result = image.find_image(screenshot, "target.png")
            
            if result:
                # 找到目标，直接点击
                x, y, w, h = result
                window.click_in_window(x + w//2, y + h//2)
                logger.info("常规识别成功")
                return True
            else:
                # 常规识别失败，使用 AI
                logger.info("常规识别失败，调用 AI 辅助")
                
                # 询问 AI 当前界面状态
                answer = ai.analyze_game_state(
                    screenshot,
                    "这是什么界面？是否有可点击的按钮？"
                )
                
                if answer:
                    logger.info(f"AI 分析结果: {answer}")
                    # 根据 AI 的回答决定下一步操作
                    # 这里可以添加更复杂的逻辑
                
                return False
                
        except Exception as e:
            logger.error(f"智能任务执行出错: {e}")
            return False
    
    def execute_normal_mode(self, context: dict) -> bool:
        """普通模式（不使用 AI）"""
        window = context['window']
        image = context['image']
        
        screenshot = window.screenshot()
        if not screenshot:
            return False
        
        result = image.find_image(screenshot, "target.png")
        if result:
            x, y, w, h = result
            window.click_in_window(x + w//2, y + h//2)
            return True
        
        return False


# 使用示例：
"""
from src.tasks.example_task import ExampleTask, LoopTask, ConditionalTask, SmartTask
from src.tasks import DailyTaskManager

# 创建任务管理器
manager = DailyTaskManager(window_controller, image_recognizer, ai_assistant)

# 添加各种任务
manager.add_task(ExampleTask())
manager.add_task(LoopTask(loop_count=3))
manager.add_task(ConditionalTask())
manager.add_task(SmartTask())

# 执行所有任务
results = manager.run_tasks()

print(f"完成: {results['completed']}, 失败: {results['failed']}")
"""
