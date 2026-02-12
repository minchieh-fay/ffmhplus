#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI 辅助模块
负责调用大模型进行未知弹窗识别和其他智能辅助功能
"""

import os
import base64
from typing import Optional, Dict, Any
from io import BytesIO
from PIL import Image
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AIAssistant:
    """AI 辅助助手"""
    
    def __init__(self, provider: str = "openai", api_key: Optional[str] = None):
        """
        初始化 AI 助手
        
        Args:
            provider: AI 服务提供商 ('openai', 'anthropic' 等)
            api_key: API 密钥
        """
        self.provider = provider
        self.api_key = api_key or os.getenv(f"{provider.upper()}_API_KEY")
        self.client = None
        
        if self.api_key:
            self._init_client()
        else:
            logger.warning(f"未设置 {provider.upper()}_API_KEY，AI 功能将不可用")
    
    def _init_client(self):
        """初始化 AI 客户端"""
        try:
            if self.provider == "openai":
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI 客户端初始化成功")
            elif self.provider == "anthropic":
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
                logger.info("Anthropic 客户端初始化成功")
            else:
                logger.error(f"不支持的 AI 提供商: {self.provider}")
        except Exception as e:
            logger.error(f"AI 客户端初始化失败: {e}")
    
    def image_to_base64(self, image: Image.Image) -> str:
        """
        将 PIL Image 转换为 base64 字符串
        
        Args:
            image: PIL Image 对象
            
        Returns:
            str: base64 编码的图片字符串
        """
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()
    
    def identify_close_button(self, screenshot: Image.Image) -> Optional[Dict[str, Any]]:
        """
        识别截图中的关闭按钮位置
        
        Args:
            screenshot: 游戏截图
            
        Returns:
            dict: 包含按钮位置信息的字典，格式如下：
                {
                    'found': bool,
                    'position': {'x': int, 'y': int, 'width': int, 'height': int},
                    'confidence': float,
                    'description': str
                }
        """
        if not self.client:
            logger.error("AI 客户端未初始化")
            return None
        
        try:
            prompt = """
            请分析这张游戏截图，找出其中的关闭按钮（可能是"X"、"叉叉"、"取消"、"关闭"等）。
            
            请以 JSON 格式返回结果：
            {
                "found": true/false,
                "position": {"x": 像素X坐标, "y": 像素Y坐标, "width": 按钮宽度, "height": 按钮高度},
                "confidence": 0-1的置信度,
                "description": "按钮的描述"
            }
            
            如果找不到关闭按钮，found 设为 false。
            """
            
            if self.provider == "openai":
                response = self._call_openai_vision(screenshot, prompt)
            elif self.provider == "anthropic":
                response = self._call_anthropic_vision(screenshot, prompt)
            else:
                logger.error(f"不支持的 AI 提供商: {self.provider}")
                return None
            
            logger.info(f"AI 识别结果: {response}")
            return response
            
        except Exception as e:
            logger.error(f"AI 识别失败: {e}")
            return None
    
    def _call_openai_vision(self, image: Image.Image, prompt: str) -> Optional[Dict]:
        """调用 OpenAI Vision API"""
        try:
            image_base64 = self.image_to_base64(image)
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            
            # 尝试解析 JSON
            import json
            result = json.loads(result_text)
            return result
            
        except Exception as e:
            logger.error(f"OpenAI API 调用失败: {e}")
            return None
    
    def _call_anthropic_vision(self, image: Image.Image, prompt: str) -> Optional[Dict]:
        """调用 Anthropic Vision API"""
        try:
            image_base64 = self.image_to_base64(image)
            
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            result_text = response.content[0].text
            
            # 尝试解析 JSON
            import json
            result = json.loads(result_text)
            return result
            
        except Exception as e:
            logger.error(f"Anthropic API 调用失败: {e}")
            return None
    
    def analyze_game_state(self, screenshot: Image.Image, question: str) -> Optional[str]:
        """
        分析游戏状态，回答特定问题
        
        Args:
            screenshot: 游戏截图
            question: 要问的问题
            
        Returns:
            str: AI 的回答
        """
        if not self.client:
            logger.error("AI 客户端未初始化")
            return None
        
        try:
            if self.provider == "openai":
                image_base64 = self.image_to_base64(screenshot)
                
                response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": question},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{image_base64}"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=300
                )
                
                return response.choices[0].message.content
            
            # 其他提供商的实现...
            
        except Exception as e:
            logger.error(f"游戏状态分析失败: {e}")
            return None
