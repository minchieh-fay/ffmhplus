#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
图像识别模块
负责游戏界面元素的识别、匹配和定位
"""

import os
import cv2
import numpy as np
from typing import Optional, Tuple, List
from PIL import Image
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ImageRecognizer:
    """图像识别器"""
    
    def __init__(self, template_dir: str = "img"):
        """
        初始化图像识别器
        
        Args:
            template_dir: 模板图片目录
        """
        self.template_dir = template_dir
        self.template_cache = {}
        
    def load_template(self, template_name: str, subdir: str = "templates") -> Optional[np.ndarray]:
        """
        加载模板图片
        
        Args:
            template_name: 模板图片名称
            subdir: 子目录名称
            
        Returns:
            numpy.ndarray: 模板图片数组，失败返回 None
        """
        cache_key = f"{subdir}/{template_name}"
        
        # 检查缓存
        if cache_key in self.template_cache:
            return self.template_cache[cache_key]
        
        # 构建完整路径
        template_path = os.path.join(self.template_dir, subdir, template_name)
        
        if not os.path.exists(template_path):
            logger.warning(f"模板图片不存在: {template_path}")
            return None
        
        try:
            # 读取图片
            template = cv2.imread(template_path)
            if template is None:
                logger.error(f"无法读取图片: {template_path}")
                return None
            
            # 缓存模板
            self.template_cache[cache_key] = template
            logger.debug(f"加载模板: {template_path}")
            return template
        except Exception as e:
            logger.error(f"加载模板失败: {e}")
            return None
    
    def find_image(
        self,
        screenshot,
        template_name: str,
        subdir: str = "templates",
        threshold: float = 0.8
    ) -> Optional[Tuple[int, int, int, int]]:
        """
        在截图中查找模板图片
        
        Args:
            screenshot: 截图对象（PIL.Image 或 numpy.ndarray）
            template_name: 模板图片名称
            subdir: 模板所在子目录
            threshold: 匹配阈值 (0-1)
            
        Returns:
            tuple: (x, y, width, height) 匹配区域，未找到返回 None
        """
        try:
            # 转换截图格式
            if isinstance(screenshot, Image.Image):
                screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            # 加载模板
            template = self.load_template(template_name, subdir)
            if template is None:
                return None
            
            # 模板匹配
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            # 检查匹配度
            if max_val >= threshold:
                h, w = template.shape[:2]
                x, y = max_loc
                logger.info(f"找到图片 {template_name}: 位置({x}, {y}), 匹配度{max_val:.2f}")
                return (x, y, w, h)
            else:
                logger.debug(f"未找到图片 {template_name}: 最高匹配度{max_val:.2f}")
                return None
        except Exception as e:
            logger.error(f"图像识别失败: {e}")
            return None
    
    def find_all_images(
        self,
        screenshot,
        template_name: str,
        subdir: str = "templates",
        threshold: float = 0.8
    ) -> List[Tuple[int, int, int, int]]:
        """
        在截图中查找所有匹配的模板图片
        
        Args:
            screenshot: 截图对象
            template_name: 模板图片名称
            subdir: 模板所在子目录
            threshold: 匹配阈值
            
        Returns:
            list: 所有匹配区域的列表 [(x, y, w, h), ...]
        """
        try:
            # 转换截图格式
            if isinstance(screenshot, Image.Image):
                screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            # 加载模板
            template = self.load_template(template_name, subdir)
            if template is None:
                return []
            
            # 模板匹配
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            h, w = template.shape[:2]
            
            # 找到所有匹配位置
            locations = np.where(result >= threshold)
            matches = []
            
            for pt in zip(*locations[::-1]):
                matches.append((pt[0], pt[1], w, h))
            
            logger.info(f"找到 {len(matches)} 个匹配: {template_name}")
            return matches
        except Exception as e:
            logger.error(f"批量图像识别失败: {e}")
            return []
    
    def save_template(self, image, template_name: str, subdir: str = "templates"):
        """
        保存图片作为模板
        
        Args:
            image: 图片对象（PIL.Image 或 numpy.ndarray）
            template_name: 保存的文件名
            subdir: 保存的子目录
        """
        try:
            save_dir = os.path.join(self.template_dir, subdir)
            os.makedirs(save_dir, exist_ok=True)
            
            save_path = os.path.join(save_dir, template_name)
            
            if isinstance(image, Image.Image):
                image.save(save_path)
            else:
                cv2.imwrite(save_path, image)
            
            logger.info(f"保存模板: {save_path}")
        except Exception as e:
            logger.error(f"保存模板失败: {e}")
    
    def clear_cache(self):
        """清空模板缓存"""
        self.template_cache.clear()
        logger.info("模板缓存已清空")
