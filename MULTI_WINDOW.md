# FFMH Plus 多窗口操作指南

## 🎯 多窗口功能概述

FFMH Plus 支持同时控制多个游戏窗口，每个窗口可以独立执行任务，同时通过**全局互斥锁**确保鼠标键盘操作不会冲突。

## 🔧 配置多窗口

### 1. 编辑配置文件

打开 `config/settings.json`，配置窗口相关参数：

```json
{
  "game": {
    "window_title": "梦幻西游",
    "window_count": 2,                    // 窗口数量
    "auto_arrange_windows": true,         // 是否自动排列窗口
    "window_positions": [                 // 每个窗口的目标位置
      {
        "x": 0,                           // 窗口1 左上角 X 坐标
        "y": 0,                           // 窗口1 左上角 Y 坐标
        "width": 800,                     // 窗口1 宽度
        "height": 600                     // 窗口1 高度
      },
      {
        "x": 810,                         // 窗口2 左上角 X 坐标
        "y": 0,                           // 窗口2 左上角 Y 坐标
        "width": 800,                     // 窗口2 宽度
        "height": 600                     // 窗口2 高度
      }
    ]
  }
}
```

### 2. 窗口位置规划建议

**双屏幕布局**：
```json
"window_positions": [
  {"x": 0, "y": 0, "width": 800, "height": 600},      // 左屏幕
  {"x": 1920, "y": 0, "width": 800, "height": 600}    // 右屏幕
]
```

**单屏幕并排**：
```json
"window_positions": [
  {"x": 0, "y": 0, "width": 800, "height": 600},      // 左侧
  {"x": 810, "y": 0, "width": 800, "height": 600}     // 右侧
]
```

**单屏幕上下**：
```json
"window_positions": [
  {"x": 0, "y": 0, "width": 800, "height": 600},      // 上方
  {"x": 0, "y": 610, "width": 800, "height": 600}     // 下方
]
```

## 🚀 启动流程

### 1. 启动游戏

确保已经启动了指定数量的游戏窗口（例如 2 个）。

### 2. 启动 FFMH Plus

```bash
python main.py
```

程序会自动：
1. 启动 Web 服务
2. 在后台线程中查找游戏窗口
3. 自动排列窗口到指定位置

### 3. 查看初始化结果

打开浏览器访问 `http://localhost:5000`，你会看到：

- **系统状态**：显示窗口初始化状态
- **窗口数量**：显示找到的窗口数量（如 2/2）
- **窗口列表**：每个窗口的详细信息和控制按钮

## 🎮 使用 Web 界面

### 全局控制

- **🔄 初始化窗口**：重新查找和排列所有窗口
- **📐 重新排列窗口**：将窗口移动到配置的位置
- **▶️ 全部开始**：启动所有窗口的任务
- **⏸️ 全部停止**：停止所有窗口的任务

### 单窗口控制

每个窗口卡片提供：

- **激活**：将该窗口置于前台
- **截图**：截取该窗口的当前画面
- **开始任务**：启动该窗口的任务

## 💻 编程接口

### 1. 获取多窗口管理器

```python
from src.core import get_multi_window_manager

# 获取全局管理器
manager = get_multi_window_manager()

# 获取窗口数量
count = manager.get_window_count()
print(f"找到 {count} 个窗口")
```

### 2. 获取单个窗口控制器

```python
# 获取第一个窗口的控制器
controller_0 = manager.get_controller(0)

# 获取第二个窗口的控制器
controller_1 = manager.get_controller(1)

# 在窗口1中点击
controller_0.click_in_window(100, 200)

# 在窗口2中截图
screenshot = controller_1.screenshot()
```

### 3. 并行执行操作

```python
# 定义要执行的函数
def take_screenshot_and_save(controller):
    screenshot = controller.screenshot()
    if screenshot:
        filename = f"window_{controller.get_window_index()}.png"
        screenshot.save(filename)
        return True
    return False

# 在所有窗口上并行执行
results = manager.execute_parallel(take_screenshot_and_save)
print(f"成功截图: {sum(results)} 个窗口")
```

### 4. 顺序执行操作

```python
# 定义要执行的函数
def click_menu(controller):
    screenshot = controller.screenshot()
    # 查找菜单按钮
    result = image_recognizer.find_image(screenshot, "menu.png")
    if result:
        x, y, w, h = result
        controller.click_in_window(x + w//2, y + h//2)
        return True
    return False

# 在所有窗口上顺序执行
results = manager.execute_sequential(click_menu)
print(f"成功点击菜单: {sum(results)} 个窗口")
```

## 🔒 互斥锁机制

### 自动互斥

所有鼠标键盘操作都自动使用全局锁，无需手动处理：

```python
# 这些操作会自动加锁，确保互斥
controller_0.click_in_window(100, 200)  # 操作1
controller_1.click_in_window(300, 400)  # 操作2（会等待操作1完成）
```

### 手动使用锁（高级）

如果需要在自定义代码中使用锁：

```python
from src.core.window import _input_lock

# 手动加锁
with _input_lock:
    # 这里的操作会与其他窗口互斥
    pyautogui.moveTo(100, 200)
    pyautogui.click()
```

## 📝 编写多窗口任务

### 示例：双窗口协同任务

```python
from src.tasks.daily import Task
import time

class DualWindowTask(Task):
    """双窗口协同任务示例"""
    
    def __init__(self):
        super().__init__("双窗口协同", "两个窗口协同完成任务")
    
    def execute(self, context):
        # 获取多窗口管理器
        from src.core import get_multi_window_manager
        manager = get_multi_window_manager()
        
        if manager.get_window_count() < 2:
            logger.error("需要至少2个窗口")
            return False
        
        # 获取两个窗口控制器
        window1 = manager.get_controller(0)
        window2 = manager.get_controller(1)
        
        # 窗口1：点击开始按钮
        screenshot1 = window1.screenshot()
        result1 = context['image'].find_image(screenshot1, "start.png")
        if result1:
            x, y, w, h = result1
            window1.click_in_window(x + w//2, y + h//2)
            logger.info("窗口1：点击开始按钮")
        
        time.sleep(1)
        
        # 窗口2：点击确认按钮
        screenshot2 = window2.screenshot()
        result2 = context['image'].find_image(screenshot2, "confirm.png")
        if result2:
            x, y, w, h = result2
            window2.click_in_window(x + w//2, y + h//2)
            logger.info("窗口2：点击确认按钮")
        
        return True
```

### 示例：多线程并行任务

```python
import threading
from src.tasks.daily import Task

class ParallelTask(Task):
    """多窗口并行任务"""
    
    def __init__(self):
        super().__init__("并行任务", "所有窗口同时执行")
    
    def execute(self, context):
        from src.core import get_multi_window_manager
        manager = get_multi_window_manager()
        
        # 定义单窗口任务
        def single_window_task(controller, image_recognizer):
            screenshot = controller.screenshot()
            result = image_recognizer.find_image(screenshot, "target.png")
            if result:
                x, y, w, h = result
                controller.click_in_window(x + w//2, y + h//2)
                return True
            return False
        
        # 并行执行
        results = manager.execute_parallel(
            single_window_task,
            context['image']
        )
        
        success_count = sum(results)
        logger.info(f"成功执行: {success_count}/{len(results)} 个窗口")
        
        return success_count > 0
```

## 🔍 调试技巧

### 1. 查看窗口状态

```python
manager = get_multi_window_manager()
status = manager.get_status()

print(f"初始化状态: {status['initialized']}")
print(f"期望窗口数: {status['expected_count']}")
print(f"实际找到: {status['found_count']}")

for win in status['windows']:
    print(f"窗口 {win['index']}: {win['title']}")
    print(f"  位置: ({win['position']['x']}, {win['position']['y']})")
    print(f"  大小: {win['position']['width']}x{win['position']['height']}")
```

### 2. 测试窗口操作

```python
# 测试所有窗口是否能正常截图
manager = get_multi_window_manager()

for i, controller in enumerate(manager.get_all_controllers()):
    screenshot = controller.screenshot()
    if screenshot:
        screenshot.save(f"test_window_{i}.png")
        print(f"窗口 {i} 截图成功")
    else:
        print(f"窗口 {i} 截图失败")
```

### 3. 日志查看

查看日志文件中的窗口操作记录：

```bash
# 查看今天的日志
tail -f logs/ffmh_$(date +%Y-%m-%d).log | grep "窗口"
```

## ⚠️ 常见问题

### 1. 找不到所有窗口

**原因**：
- 游戏窗口未启动
- 窗口标题不匹配
- 窗口被最小化

**解决**：
```python
# 查看所有窗口标题
import pygetwindow as gw
print(gw.getAllTitles())

# 确保窗口标题包含配置中的 window_title
```

### 2. 窗口操作冲突

**原因**：没有使用互斥锁

**解决**：使用 `WindowController` 的方法，它们已经内置了互斥锁。

### 3. 窗口位置不准确

**原因**：窗口有边框和标题栏

**解决**：调整配置中的坐标，考虑窗口边框的偏移。

## 🎯 最佳实践

1. **启动顺序**：先启动游戏，再启动 FFMH Plus
2. **窗口排列**：使用自动排列功能，确保窗口位置一致
3. **任务设计**：优先使用并行执行，提高效率
4. **错误处理**：任务中添加充分的错误处理和日志
5. **资源管理**：长时间运行时定期清理图像缓存

## 📚 API 参考

### MultiWindowManager

- `initialize()` - 初始化所有窗口
- `get_controller(index)` - 获取指定窗口控制器
- `get_all_controllers()` - 获取所有控制器
- `get_window_count()` - 获取窗口数量
- `arrange_windows()` - 排列所有窗口
- `execute_parallel(func, *args)` - 并行执行
- `execute_sequential(func, *args)` - 顺序执行
- `get_status()` - 获取状态信息

### WindowController

- `find_window()` - 查找窗口
- `activate_window()` - 激活窗口
- `click_in_window(x, y)` - 点击（带锁）
- `screenshot()` - 截图
- `move_and_resize()` - 移动和调整大小
- `get_window_index()` - 获取窗口索引

---

**祝你使用愉快！** 🎮🎮
