# 🚀 FFMH Plus 快速开始

## 5 分钟快速上手指南

### 第一步：安装依赖（2分钟）

```bash
# 进入项目目录
cd /Users/minchiehfay/Desktop/work/git/ffmhplus

# 安装依赖
pip install -r requirements.txt
```

### 第二步：启动程序（1分钟）

```bash
# 启动 Web 服务
python main.py
```

看到以下输出表示启动成功：

```
============================================================
FFMH Plus 启动中...
============================================================
配置加载成功: FFMH Plus
Web 服务启动: http://0.0.0.0:5000
按 Ctrl+C 停止服务
```

### 第三步：打开控制面板（1分钟）

在浏览器中访问：

```
http://localhost:5000
```

你会看到一个漂亮的控制面板！

### 第四步：测试功能（1分钟）

1. **启动游戏**（梦幻西游手游）
2. 在控制面板点击 **"激活游戏窗口"**
3. 点击 **"截图"** 测试截图功能

如果能看到游戏截图，说明一切正常！✅

---

## 📝 接下来做什么？

### 准备图片模板

将游戏中需要识别的元素截图保存到 `img/templates/` 目录：

```bash
# 创建一些示例图片
img/templates/
├── menu.png       # 主菜单按钮
├── start.png      # 开始按钮
└── confirm.png    # 确认按钮
```

### 编写第一个任务

创建文件 `src/tasks/my_first_task.py`：

```python
from .daily import Task
import time

class MyFirstTask(Task):
    def __init__(self):
        super().__init__("我的第一个任务", "这是一个测试任务")
    
    def execute(self, context):
        window = context['window']
        image = context['image']
        
        # 1. 截图
        screenshot = window.screenshot()
        if not screenshot:
            return False
        
        # 2. 查找菜单按钮
        result = image.find_image(screenshot, "menu.png")
        if result:
            x, y, w, h = result
            # 点击按钮中心
            window.click_in_window(x + w//2, y + h//2)
            time.sleep(1)
            return True
        
        return False
```

### 运行你的任务

修改 `src/web/routes.py`，在 `start_tasks()` 函数中添加：

```python
from ..tasks.my_first_task import MyFirstTask

@app.route('/api/tasks/start', methods=['POST'])
def start_tasks():
    if not task_manager:
        init_controllers(app.config)
    
    # 清空旧任务
    task_manager.clear_tasks()
    
    # 添加你的任务
    task_manager.add_task(MyFirstTask())
    
    # 执行任务
    results = task_manager.run_tasks()
    return jsonify(results)
```

然后在 Web 界面点击 **"开始任务"**！

---

## 🎯 常用操作速查

### 修改游戏窗口标题

编辑 `config/settings.json`：

```json
{
  "game": {
    "window_title": "你的游戏窗口标题"
  }
}
```

### 调整图像识别灵敏度

```python
# 严格匹配（推荐 0.85-0.95）
result = image.find_image(screenshot, "button.png", threshold=0.9)

# 宽松匹配（推荐 0.7-0.8）
result = image.find_image(screenshot, "button.png", threshold=0.75)
```

### 启用 AI 功能

1. 复制环境变量模板：
   ```bash
   cp config/.env.example .env
   ```

2. 编辑 `.env` 文件，填入你的 API Key：
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

3. 修改 `config/settings.json`：
   ```json
   {
     "ai": {
       "enabled": true,
       "provider": "openai"
     }
   }
   ```

### 查看日志

```bash
# 查看今天的日志
tail -f logs/ffmh_$(date +%Y-%m-%d).log

# 查看错误日志
tail -f logs/error_$(date +%Y-%m-%d).log
```

---

## ⚠️ 常见问题快速解决

### 问题1：找不到游戏窗口

**解决**：
```python
# 在 Python 中运行这段代码，查看所有窗口标题
import pygetwindow as gw
print(gw.getAllTitles())
```

找到你的游戏窗口标题，然后修改 `config/settings.json`。

### 问题2：图像识别失败

**解决**：
1. 重新截取更清晰的模板图片
2. 降低匹配阈值（threshold）
3. 确保游戏分辨率不变

### 问题3：程序启动失败

**解决**：
```bash
# 检查依赖是否安装完整
pip install -r requirements.txt --upgrade

# 查看详细错误信息
python main.py
```

---

## 📚 进阶学习

- 📖 详细使用指南：[USAGE.md](USAGE.md)
- 🏗️ 项目结构说明：[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
- 📝 完整文档：[README.md](README.md)

---

## 💡 小贴士

1. **先测试后自动化**：先手动测试任务流程，确保可行后再编写代码
2. **多用日志**：在关键步骤添加日志，方便调试
3. **截图命名规范**：使用描述性的文件名，如 `button_confirm.png`
4. **逐步添加任务**：从简单任务开始，逐步增加复杂度
5. **备份图片资源**：定期备份 `img/` 目录

---

## 🎉 开始你的自动化之旅！

现在你已经掌握了基础知识，可以开始创建自己的自动化任务了！

**祝你使用愉快！** 🚀

---

## 需要帮助？

- 查看日志文件：`logs/`
- 阅读源码注释
- 参考示例任务：`src/tasks/daily.py`
