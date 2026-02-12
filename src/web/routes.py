#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Flask 路由定义
"""

from flask import render_template, jsonify, request
from ..core import WindowController, ImageRecognizer, AIAssistant, get_multi_window_manager
from ..tasks import DailyTaskManager
from ..utils.logger import get_logger

logger = get_logger(__name__)

# 全局实例
image_recognizer = None
ai_assistant = None
task_managers = []  # 每个窗口一个任务管理器


def register_routes(app):
    """注册所有路由"""
    
    @app.route('/')
    def index():
        """主页"""
        return render_template('index.html')
    
    @app.route('/api/status')
    def get_status():
        """获取系统状态"""
        manager = get_multi_window_manager()
        
        if not manager:
            return jsonify({
                "status": "ok",
                "initialized": False,
                "windows": []
            })
        
        # 获取多窗口状态
        multi_status = manager.get_status()
        
        # 添加任务运行状态
        task_status = []
        for i, tm in enumerate(task_managers):
            task_status.append({
                'window_index': i,
                'running': tm.is_running if tm else False
            })
        
        return jsonify({
            "status": "ok",
            "initialized": multi_status['initialized'],
            "expected_count": multi_status['expected_count'],
            "found_count": multi_status['found_count'],
            "windows": multi_status['windows'],
            "tasks": task_status
        })
    
    @app.route('/api/tasks/start', methods=['POST'])
    def start_tasks():
        """启动任务"""
        manager = get_multi_window_manager()
        
        if not manager or not manager.initialized:
            return jsonify({
                "status": "error",
                "message": "窗口未初始化，请先初始化窗口"
            }), 400
        
        # 确保任务管理器已初始化
        if not task_managers:
            init_task_managers(app.config)
        
        try:
            # 获取请求参数
            data = request.get_json() or {}
            window_index = data.get('window_index', -1)  # -1 表示所有窗口
            
            if window_index >= 0:
                # 启动指定窗口的任务
                if window_index < len(task_managers):
                    # 这里可以添加具体的任务
                    results = {"status": "started", "message": f"窗口 {window_index} 任务已启动"}
                else:
                    return jsonify({"status": "error", "message": "窗口索引无效"}), 400
            else:
                # 启动所有窗口的任务
                results = {"status": "started", "message": f"所有 {len(task_managers)} 个窗口的任务已启动"}
            
            return jsonify(results)
        except Exception as e:
            logger.error(f"启动任务失败: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500
    
    @app.route('/api/tasks/stop', methods=['POST'])
    def stop_tasks():
        """停止任务"""
        if not task_managers:
            return jsonify({"status": "error", "message": "任务管理器未初始化"}), 400
        
        # 获取请求参数
        data = request.get_json() or {}
        window_index = data.get('window_index', -1)
        
        if window_index >= 0:
            # 停止指定窗口的任务
            if window_index < len(task_managers):
                task_managers[window_index].is_running = False
                return jsonify({"status": "stopped", "message": f"窗口 {window_index} 任务已停止"})
            else:
                return jsonify({"status": "error", "message": "窗口索引无效"}), 400
        else:
            # 停止所有任务
            for tm in task_managers:
                tm.is_running = False
            return jsonify({"status": "stopped", "message": "所有任务已停止"})
    
    @app.route('/api/window/init', methods=['POST'])
    def init_windows():
        """初始化/刷新游戏窗口"""
        manager = get_multi_window_manager()
        
        if not manager:
            return jsonify({"status": "error", "message": "窗口管理器未创建"}), 500
        
        success = manager.initialize()
        
        if success:
            # 初始化任务管理器
            init_task_managers(app.config)
            
            status = manager.get_status()
            return jsonify({
                "status": "success",
                "message": f"成功初始化 {status['found_count']} 个窗口",
                "windows": status['windows']
            })
        else:
            return jsonify({
                "status": "failed",
                "message": "未找到游戏窗口，请确保游戏已启动"
            }), 400
    
    @app.route('/api/window/activate', methods=['POST'])
    def activate_window():
        """激活游戏窗口"""
        manager = get_multi_window_manager()
        
        if not manager or not manager.initialized:
            return jsonify({"status": "error", "message": "窗口未初始化"}), 400
        
        # 获取请求参数
        data = request.get_json() or {}
        window_index = data.get('window_index', 0)
        
        controller = manager.get_controller(window_index)
        if not controller:
            return jsonify({"status": "error", "message": "窗口索引无效"}), 400
        
        success = controller.activate_window()
        
        return jsonify({
            "status": "success" if success else "failed",
            "message": f"窗口 {window_index} 已激活" if success else "激活窗口失败"
        })
    
    @app.route('/api/window/arrange', methods=['POST'])
    def arrange_windows():
        """重新排列所有窗口"""
        manager = get_multi_window_manager()
        
        if not manager or not manager.initialized:
            return jsonify({"status": "error", "message": "窗口未初始化"}), 400
        
        try:
            manager.arrange_windows()
            return jsonify({"status": "success", "message": "窗口已重新排列"})
        except Exception as e:
            logger.error(f"排列窗口失败: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500
    
    @app.route('/api/screenshot', methods=['GET'])
    def take_screenshot():
        """获取游戏截图"""
        manager = get_multi_window_manager()
        
        if not manager or not manager.initialized:
            return jsonify({"status": "error", "message": "窗口未初始化"}), 400
        
        # 获取窗口索引参数
        window_index = request.args.get('window_index', 0, type=int)
        
        controller = manager.get_controller(window_index)
        if not controller:
            return jsonify({"status": "error", "message": "窗口索引无效"}), 400
        
        try:
            screenshot = controller.screenshot()
            if screenshot:
                # 将截图转换为 base64 返回
                import io
                import base64
                
                img_io = io.BytesIO()
                screenshot.save(img_io, 'PNG')
                img_io.seek(0)
                img_base64 = base64.b64encode(img_io.getvalue()).decode()
                
                return jsonify({
                    "status": "success",
                    "window_index": window_index,
                    "image": f"data:image/png;base64,{img_base64}"
                })
            else:
                return jsonify({"status": "error", "message": "截图失败"}), 500
        except Exception as e:
            logger.error(f"截图失败: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500


def init_task_managers(config: dict):
    """初始化任务管理器"""
    global image_recognizer, ai_assistant, task_managers
    
    logger.info("初始化任务管理器...")
    
    # 初始化图像识别器（如果还没有）
    if not image_recognizer:
        template_dir = config.get('image', {}).get('template_dir', 'img')
        image_recognizer = ImageRecognizer(template_dir)
    
    # 初始化 AI 助手（如果还没有）
    if not ai_assistant:
        ai_enabled = config.get('ai', {}).get('enabled', False)
        if ai_enabled:
            provider = config.get('ai', {}).get('provider', 'openai')
            ai_assistant = AIAssistant(provider)
    
    # 为每个窗口创建任务管理器
    manager = get_multi_window_manager()
    if manager:
        task_managers.clear()
        for controller in manager.get_all_controllers():
            tm = DailyTaskManager(controller, image_recognizer, ai_assistant)
            task_managers.append(tm)
        
        logger.info(f"创建了 {len(task_managers)} 个任务管理器")
    else:
        logger.warning("窗口管理器未初始化")
