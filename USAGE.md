# FFMH Plus 使用指南

## 📦 安装步骤

### 1. 克隆或下载项目

```bash
cd /path/to/ffmhplus
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量（可选）

如果需要使用 AI 功能，复制环境变量模板并填入你的 API Key：

```bash
cp config/.env.example .env
```

编辑 `.env` 文件，填入你的 API Key：

```
OPENAI_API_KEY=sk-your-key-here
# 或
ANTHROPIC_API_KEY=your-key-here
```

### 5. 配置设置（可选）

编辑 `config/settings.json` 来自定义配置：

```json
{
  "game": {
    "window_title": "梦幻西游",  // 修改为你的游戏窗口标题
    "screenshot_interval": 0.5,
    "action_delay": 0.3
  },
  "ai": {
    "enabled": true,  // 启用 AI 功能
    "provider": "openai"  // 或 "anthropic"
  }
}
```

## 🚀 启动程序

```bash
python main.py
```

启动后，打开浏览器访问：

```
http://localhost:5000
```

## 🎮 使用流程

### 1. 准备工作

- 确保游戏已经启动
- 游戏窗口标题包含配置中的 `window_title`（默认"梦幻西游"）

### 2. 激活游戏窗口

在 Web 界面点击 **"激活游戏窗口"** 按钮，确保程序能找到游戏窗口。

### 3. 准备图片模板

将游戏中需要识别的元素截图保存到 `img/templates/` 目录：

```
img/
├── templates/      # 通用模板图片
│   ├── menu.png   # 菜单按钮
│   ├── start.png  # 开始按钮
│   └── ...
└── cancel/         # 关闭按钮图片库
    ├── close.png
    ├── cancel.png
    └── x_button.png
```

### 4. 编写任务脚本

在 `src/tasks/` 目录创建自定义任务，例如：

```python
# src/tasks/my_task.py
from .daily import Task
import time

class MyCustomTask(Task):
    def __init__(self):
        super().__init__("我的任务", "这是一个自定义任务")
    
    def execute(self, context):
        window = context['window']
        image = context['image']
        
        # 1. 截图
        screenshot = window.screenshot()
        
        # 2. 查找并点击菜单
        result = image.find_image(screenshot, "menu.png")
        if result:
            x, y, w, h = result
            window.click_in_window(x + w//2, y + h//2)
            time.sleep(1)
        
        # 3. 继续其他操作...
        
        return True  # 返回成功
```

### 5. 注册和运行任务

在 `src/web/routes.py` 中添加任务：

```python
from ..tasks.my_task import MyCustomTask

@app.route('/api/tasks/start', methods=['POST'])
def start_tasks():
    if not task_manager:
        init_controllers(app.config)
    
    # 添加任务
    task_manager.clear_tasks()
    task_manager.add_task(MyCustomTask())
    
    # 执行任务
    results = task_manager.run_tasks()
    return jsonify(results)
```

## 📸 图像识别最佳实践

### 截图技巧

1. **清晰度**：确保截图清晰，不要有模糊
2. **大小适中**：截取关键区域即可，不要太大或太小
3. **避免动画**：截取静态状态的图片
4. **多样本**：同一个元素可以准备多个不同状态的图片

### 命名规范

```
img/templates/
├── menu_main.png       # 主菜单按钮
├── menu_settings.png   # 设置菜单
├── button_confirm.png  # 确认按钮
└── icon_task.png       # 任务图标
```

### 匹配阈值调整

在代码中调整匹配阈值（0-1）：

```python
# 严格匹配
result = image.find_image(screenshot, "menu.png", threshold=0.9)

# 宽松匹配
result = image.find_image(screenshot, "menu.png", threshold=0.7)
```

## 🤖 AI 辅助功能

### 启用 AI

1. 在 `config/settings.json` 中设置：
   ```json
   {
     "ai": {
       "enabled": true,
       "provider": "openai"
     }
   }
   ```

2. 设置环境变量（`.env` 文件）

### AI 识别弹窗

当图像识别失败时，AI 会自动识别未知弹窗的关闭按钮：

```python
# 在任务中使用
task_manager.handle_popup()  # 自动处理弹窗
```

### 手动调用 AI

```python
from src.core import AIAssistant

ai = AIAssistant(provider="openai")
screenshot = window.screenshot()

# 识别关闭按钮
result = ai.identify_close_button(screenshot)
if result and result['found']:
    pos = result['position']
    window.click_in_window(pos['x'], pos['y'])
```

## 🔧 高级功能

### 自定义窗口控制

```python
from src.core import WindowController

window = WindowController("游戏窗口标题")

# 查找窗口
if window.find_window():
    # 激活窗口
    window.activate_window()
    
    # 获取窗口区域
    region = window.get_window_region()
    
    # 点击相对坐标
    window.click_in_window(100, 200, relative=True)
    
    # 截图
    screenshot = window.screenshot()
```

### 批量图像识别

```python
from src.core import ImageRecognizer

image = ImageRecognizer()

# 查找所有匹配
matches = image.find_all_images(screenshot, "coin.png", threshold=0.8)

for x, y, w, h in matches:
    print(f"找到金币: ({x}, {y})")
```

### 任务链式执行

```python
from src.tasks import DailyTaskManager

# 创建多个任务
task1 = MyTask1()
task2 = MyTask2()
task3 = MyTask3()

# 添加到管理器
task_manager.add_task(task1)
task_manager.add_task(task2)
task_manager.add_task(task3)

# 顺序执行
results = task_manager.run_tasks()

# 查看结果
print(f"完成: {results['completed']}, 失败: {results['failed']}")
```

## 📝 日志查看

日志文件位于 `logs/` 目录：

- `ffmh_YYYY-MM-DD.log` - 所有日志
- `error_YYYY-MM-DD.log` - 仅错误日志

## ⚠️ 常见问题

### 1. 找不到游戏窗口

**解决方法**：
- 检查游戏是否已启动
- 修改 `config/settings.json` 中的 `window_title`
- 使用 `pygetwindow.getAllTitles()` 查看所有窗口标题

### 2. 图像识别失败

**解决方法**：
- 降低匹配阈值（threshold）
- 重新截取更清晰的模板图片
- 确保游戏分辨率和截图时一致

### 3. AI 功能不可用

**解决方法**：
- 检查 API Key 是否正确设置
- 确认网络连接正常
- 查看日志中的错误信息

### 4. 程序运行卡顿

**解决方法**：
- 增加 `action_delay` 延迟时间
- 减少截图频率
- 清空图像识别缓存：`image.clear_cache()`

## 🔄 从旧版本迁移

如果你有旧版本的代码（`/Users/minchiehfay/Desktop/work/git/ffmh`），可以逐步迁移：

1. **复制图片资源**：
   ```bash
   cp -r /path/to/old/img/* ./img/
   ```

2. **迁移任务逻辑**：
   - 将旧的任务代码改写为 `Task` 类
   - 使用新的 API 接口

3. **测试验证**：
   - 先测试单个任务
   - 逐步添加更多任务

## 📚 API 参考

### Web API 端点

- `GET /` - 主页
- `GET /api/status` - 获取系统状态
- `POST /api/tasks/start` - 启动任务
- `POST /api/tasks/stop` - 停止任务
- `POST /api/window/activate` - 激活游戏窗口
- `GET /api/screenshot` - 获取截图

### Python API

详见各模块的文档字符串（docstring）。

## 💡 开发建议

1. **模块化设计**：每个任务独立成一个类
2. **错误处理**：使用 try-except 捕获异常
3. **日志记录**：关键步骤添加日志
4. **配置外置**：避免硬编码，使用配置文件
5. **测试驱动**：编写单元测试验证功能

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**祝使用愉快！** 🎉
