# FFMH Plus 项目结构说明

## 📂 目录结构

```
ffmhplus/
├── README.md                   # 项目说明文档
├── USAGE.md                    # 使用指南
├── PROJECT_STRUCTURE.md        # 项目结构说明（本文件）
├── LICENSE                     # 许可证
├── .gitignore                  # Git 忽略文件
├── main.py                     # 程序主入口
├── requirements.txt            # Python 依赖列表
│
├── config/                     # 配置文件目录
│   ├── settings.json          # 主配置文件
│   └── .env.example           # 环境变量模板
│
├── src/                        # 源代码目录
│   ├── __init__.py
│   │
│   ├── core/                  # 核心功能模块
│   │   ├── __init__.py
│   │   ├── window.py         # 窗口控制模块
│   │   ├── image.py          # 图像识别模块
│   │   └── ai.py             # AI 辅助模块
│   │
│   ├── tasks/                 # 任务脚本模块
│   │   ├── __init__.py
│   │   └── daily.py          # 日常任务管理
│   │
│   ├── web/                   # Web 服务模块
│   │   ├── __init__.py
│   │   ├── app.py            # Flask 应用
│   │   ├── routes.py         # 路由定义
│   │   └── templates/        # HTML 模板
│   │       └── index.html    # 主页面
│   │
│   └── utils/                 # 工具模块
│       ├── __init__.py
│       ├── logger.py         # 日志工具
│       └── config.py         # 配置管理
│
├── img/                        # 图像资源目录
│   ├── templates/             # 通用模板图片
│   └── cancel/                # 关闭按钮图片库
│
├── logs/                       # 日志文件目录
│   ├── ffmh_YYYY-MM-DD.log   # 每日日志
│   └── error_YYYY-MM-DD.log  # 错误日志
│
└── tests/                      # 测试文件目录
    └── __init__.py
```

## 📦 核心模块说明

### 1. main.py - 程序入口

**功能**：
- 初始化日志系统
- 加载配置文件
- 创建并启动 Flask Web 服务

**使用**：
```bash
python main.py
```

---

### 2. src/core/ - 核心功能模块

#### 2.1 window.py - 窗口控制模块

**类**：`WindowController`

**功能**：
- 查找游戏窗口
- 激活窗口（置于前台）
- 获取窗口位置和大小
- 在窗口内点击指定位置
- 截取窗口截图

**主要方法**：
```python
controller = WindowController("梦幻西游")
controller.find_window()           # 查找窗口
controller.activate_window()       # 激活窗口
controller.click_in_window(x, y)   # 点击位置
screenshot = controller.screenshot() # 截图
```

**依赖**：
- `pygetwindow` - 窗口管理
- `pyautogui` - 鼠标键盘控制

---

#### 2.2 image.py - 图像识别模块

**类**：`ImageRecognizer`

**功能**：
- 加载模板图片（带缓存）
- 在截图中查找模板图片
- 批量查找所有匹配
- 保存新的模板图片

**主要方法**：
```python
recognizer = ImageRecognizer("img")
template = recognizer.load_template("menu.png")
result = recognizer.find_image(screenshot, "menu.png", threshold=0.8)
matches = recognizer.find_all_images(screenshot, "coin.png")
recognizer.save_template(image, "new_button.png", subdir="cancel")
```

**依赖**：
- `opencv-python` - 图像处理
- `numpy` - 数组操作
- `pillow` - 图片处理

---

#### 2.3 ai.py - AI 辅助模块

**类**：`AIAssistant`

**功能**：
- 调用大模型 API（OpenAI / Anthropic）
- 识别未知弹窗的关闭按钮
- 分析游戏状态

**主要方法**：
```python
ai = AIAssistant(provider="openai")
result = ai.identify_close_button(screenshot)
answer = ai.analyze_game_state(screenshot, "当前是什么界面？")
```

**依赖**：
- `openai` - OpenAI API
- `anthropic` - Anthropic API

**配置**：
需要在 `.env` 文件中设置 API Key：
```
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
```

---

### 3. src/tasks/ - 任务脚本模块

#### 3.1 daily.py - 日常任务管理

**类**：
- `Task` - 任务基类
- `DailyTaskManager` - 任务管理器

**功能**：
- 定义任务执行框架
- 管理任务队列
- 顺序执行任务
- 处理弹窗遮挡
- 智能查找并点击图片

**使用示例**：

**创建自定义任务**：
```python
from src.tasks.daily import Task

class MyTask(Task):
    def __init__(self):
        super().__init__("我的任务", "任务描述")
    
    def execute(self, context):
        window = context['window']
        image = context['image']
        
        # 任务逻辑
        screenshot = window.screenshot()
        result = image.find_image(screenshot, "button.png")
        if result:
            x, y, w, h = result
            window.click_in_window(x + w//2, y + h//2)
            return True
        return False
```

**执行任务**：
```python
from src.tasks import DailyTaskManager

manager = DailyTaskManager(window_controller, image_recognizer, ai_assistant)
manager.add_task(MyTask())
results = manager.run_tasks()
```

**弹窗处理机制**：
```python
# 自动处理弹窗（先用已知图片，失败后用 AI）
manager.handle_popup()

# 智能查找并点击（失败时自动处理弹窗）
manager.find_and_click("menu.png", max_retries=3)
```

---

### 4. src/web/ - Web 服务模块

#### 4.1 app.py - Flask 应用

**功能**：
- 创建 Flask 应用实例
- 配置 CORS
- 注册路由

#### 4.2 routes.py - 路由定义

**API 端点**：

| 端点 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 主页面 |
| `/api/status` | GET | 获取系统状态 |
| `/api/tasks/start` | POST | 启动任务 |
| `/api/tasks/stop` | POST | 停止任务 |
| `/api/window/activate` | POST | 激活游戏窗口 |
| `/api/screenshot` | GET | 获取游戏截图 |

**响应格式**：
```json
{
  "status": "success",
  "data": {},
  "message": "操作成功"
}
```

#### 4.3 templates/index.html - Web 界面

**功能**：
- 实时显示系统状态
- 控制任务执行
- 查看游戏截图
- 显示运行日志

**技术栈**：
- 原生 JavaScript
- Fetch API
- 响应式设计

---

### 5. src/utils/ - 工具模块

#### 5.1 logger.py - 日志工具

**功能**：
- 统一的日志记录
- 控制台彩色输出
- 文件日志（按天轮转）
- 错误日志单独记录

**使用**：
```python
from src.utils.logger import get_logger

logger = get_logger(__name__)
logger.info("信息日志")
logger.warning("警告日志")
logger.error("错误日志")
```

**日志格式**：
```
2024-02-12 10:30:45 | INFO     | module:function:123 - 日志消息
```

**依赖**：
- `loguru` - 现代化日志库

---

#### 5.2 config.py - 配置管理

**功能**：
- 加载配置文件
- 合并默认配置和用户配置
- 保存配置
- 通过路径获取配置值

**使用**：
```python
from src.utils.config import load_config, get_config_value

config = load_config("config/settings.json")
port = get_config_value(config, "server.port", default=5000)
```

**配置文件**：`config/settings.json`

---

## 🔧 配置文件说明

### config/settings.json

```json
{
  "app_name": "FFMH Plus",
  "version": "2.0.0",
  
  "server": {
    "host": "0.0.0.0",      // 服务器地址
    "port": 5000,            // 端口号
    "debug": false           // 调试模式
  },
  
  "game": {
    "window_title": "梦幻西游",  // 游戏窗口标题
    "screenshot_interval": 0.5,  // 截图间隔（秒）
    "action_delay": 0.3          // 操作延迟（秒）
  },
  
  "image": {
    "template_dir": "img",       // 模板图片目录
    "match_threshold": 0.8,      // 匹配阈值（0-1）
    "save_screenshots": true     // 是否保存截图
  },
  
  "ai": {
    "enabled": false,            // 是否启用 AI
    "provider": "openai",        // AI 提供商
    "model": "gpt-4o",          // 模型名称
    "max_retries": 3             // 最大重试次数
  },
  
  "logging": {
    "level": "INFO",             // 日志级别
    "dir": "logs"                // 日志目录
  }
}
```

### config/.env.example

```bash
# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

---

## 📸 图像资源说明

### img/templates/ - 通用模板图片

存放游戏界面元素的截图，用于图像识别：

```
img/templates/
├── menu.png           # 菜单按钮
├── start.png          # 开始按钮
├── confirm.png        # 确认按钮
└── ...
```

**命名规范**：
- 使用小写字母和下划线
- 描述性命名
- 例如：`button_confirm.png`, `icon_task.png`

### img/cancel/ - 关闭按钮图片库

存放各种关闭按钮的截图：

```
img/cancel/
├── close.png          # 标准关闭按钮
├── cancel.png         # 取消按钮
├── x_button.png       # X 按钮
└── close_xxxxx.png    # AI 识别后自动保存的按钮
```

**特点**：
- 程序会优先使用这个目录下的图片尝试关闭弹窗
- AI 识别到新的关闭按钮后会自动保存到这里
- 随着使用时间增长，识别库会越来越完善

---

## 🧪 测试目录

### tests/

存放单元测试和集成测试：

```python
# tests/test_window.py
import unittest
from src.core import WindowController

class TestWindowController(unittest.TestCase):
    def test_find_window(self):
        controller = WindowController("测试窗口")
        result = controller.find_window()
        self.assertIsInstance(result, bool)
```

---

## 📊 依赖关系图

```
main.py
  └── src.web.app
      ├── src.web.routes
      │   ├── src.core.window
      │   ├── src.core.image
      │   ├── src.core.ai
      │   └── src.tasks.daily
      │       ├── src.core.window
      │       ├── src.core.image
      │       └── src.core.ai
      ├── src.utils.logger
      └── src.utils.config
```

---

## 🚀 扩展开发指南

### 添加新的任务

1. 在 `src/tasks/` 创建新文件
2. 继承 `Task` 基类
3. 实现 `execute` 方法
4. 在 `routes.py` 中注册任务

### 添加新的 API 端点

1. 在 `src/web/routes.py` 添加路由函数
2. 使用 `@app.route()` 装饰器
3. 返回 JSON 格式响应

### 添加新的识别模板

1. 截取游戏界面元素
2. 保存到 `img/templates/`
3. 在任务中使用 `image.find_image()`

### 自定义 AI 提示词

修改 `src/core/ai.py` 中的 `prompt` 变量，调整 AI 识别行为。

---

## 📝 代码风格

- **编码**：UTF-8
- **缩进**：4 个空格
- **命名**：
  - 类名：大驼峰 `MyClass`
  - 函数/变量：小写下划线 `my_function`
  - 常量：大写下划线 `MY_CONSTANT`
- **文档字符串**：使用 Google 风格

---

## 🔄 版本历史

- **v2.0.0** - 重构版本
  - 模块化架构
  - Web 控制界面
  - AI 辅助识别
  - 完善的日志系统

---

**如有疑问，请参考 USAGE.md 或查看源码注释。**
