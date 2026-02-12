# 更新日志

## v2.0.0 - 多窗口重构版 (2024-02-12)

### 🎉 重大更新

#### 1. 多窗口支持
- ✅ 支持同时控制多个游戏窗口（可配置数量）
- ✅ 全局互斥锁机制，确保鼠标键盘操作不冲突
- ✅ 每个窗口独立的任务管理器
- ✅ 支持并行和顺序执行任务
- ✅ 自动窗口排列功能

#### 2. 自动初始化
- ✅ 程序启动时自动查找游戏窗口
- ✅ 自动调整窗口位置到配置的坐标
- ✅ 后台异步初始化，不阻塞 Web 服务启动
- ✅ 初始化失败时的友好提示

#### 3. 核心模块

**MultiWindowManager** - 新增多窗口管理器
- 统一管理所有游戏窗口
- 提供并行/顺序执行接口
- 窗口状态查询和刷新
- 全局窗口排列

**WindowController** - 增强窗口控制器
- 支持窗口索引（多窗口识别）
- 点击操作自动加互斥锁
- 窗口移动和调整大小
- 目标位置设置

#### 4. Web 界面升级
- 🎨 全新多窗口控制界面
- 📊 实时显示所有窗口状态
- 🎮 每个窗口独立控制按钮
- 📸 支持指定窗口截图
- 🔄 一键初始化和排列窗口
- ▶️ 全局/单窗口任务控制

#### 5. API 增强

新增 API 端点：
- `POST /api/window/init` - 初始化/刷新窗口
- `POST /api/window/arrange` - 重新排列窗口
- `POST /api/window/activate` - 激活指定窗口（支持 window_index）
- `GET /api/screenshot?window_index=N` - 获取指定窗口截图
- `POST /api/tasks/start` - 启动任务（支持 window_index）
- `POST /api/tasks/stop` - 停止任务（支持 window_index）

#### 6. 配置增强

新增配置项：
```json
{
  "game": {
    "window_count": 2,              // 窗口数量
    "auto_arrange_windows": true,   // 自动排列
    "window_positions": [...]       // 窗口位置配置
  }
}
```

#### 7. 文档完善
- 📖 新增 `MULTI_WINDOW.md` - 多窗口使用指南
- 📝 更新 `README.md` - 项目说明
- 🚀 更新 `QUICKSTART.md` - 快速开始
- 📚 更新 `USAGE.md` - 使用手册

### 🔧 技术改进

1. **线程安全**
   - 全局互斥锁保护鼠标键盘操作
   - 线程安全的窗口管理器
   - 后台异步初始化

2. **代码结构**
   - 新增 `src/core/multi_window.py` 模块
   - 优化 `src/core/window.py` 支持多窗口
   - 重构 `src/web/routes.py` API 路由
   - 更新 `main.py` 启动流程

3. **性能优化**
   - 窗口状态缓存
   - 图像识别缓存复用
   - 并行任务执行

### 📦 依赖更新

无新增依赖，保持原有依赖列表。

### 🐛 Bug 修复

- 修复单窗口模式下的兼容性问题
- 优化窗口查找逻辑
- 改进错误处理和日志输出

### ⚠️ 破坏性变更

#### API 变更
- `GET /api/status` 返回格式变更，新增多窗口信息
- `POST /api/window/activate` 需要传入 `window_index` 参数
- `GET /api/screenshot` 需要传入 `window_index` 查询参数

#### 配置变更
- `config/settings.json` 新增 `game.window_count` 等配置项

#### 代码变更
- `src/web/routes.py` 中的全局变量从单个改为列表
- 任务管理器从单例改为每窗口一个实例

### 🔄 迁移指南

#### 从 v1.x 迁移到 v2.0

1. **更新配置文件**
   ```json
   {
     "game": {
       "window_count": 1,  // 如果只用一个窗口，设为 1
       "auto_arrange_windows": false,  // 单窗口可关闭自动排列
       "window_positions": [
         {"x": 0, "y": 0, "width": 800, "height": 600}
       ]
     }
   }
   ```

2. **更新 API 调用**
   ```javascript
   // 旧版本
   fetch('/api/window/activate', { method: 'POST' })
   
   // 新版本
   fetch('/api/window/activate', {
     method: 'POST',
     headers: { 'Content-Type': 'application/json' },
     body: JSON.stringify({ window_index: 0 })
   })
   ```

3. **更新任务代码**
   ```python
   # 旧版本
   from src.core import WindowController
   controller = WindowController()
   
   # 新版本（单窗口）
   from src.core import get_multi_window_manager
   manager = get_multi_window_manager()
   controller = manager.get_controller(0)
   
   # 新版本（多窗口）
   controllers = manager.get_all_controllers()
   for controller in controllers:
       # 处理每个窗口
       pass
   ```

### 📝 使用示例

#### 启动程序
```bash
python main.py
```

程序会自动：
1. 启动 Web 服务（http://localhost:5000）
2. 查找游戏窗口
3. 排列窗口到指定位置

#### Web 界面操作
1. 打开浏览器访问 http://localhost:5000
2. 查看窗口列表和状态
3. 点击"初始化窗口"（如果自动初始化失败）
4. 使用单窗口控制或全局控制

#### 编程示例
```python
from src.core import get_multi_window_manager

# 获取管理器
manager = get_multi_window_manager()

# 并行截图
def screenshot_task(controller):
    return controller.screenshot()

screenshots = manager.execute_parallel(screenshot_task)
```

### 🎯 下一步计划

- [ ] 添加窗口分组功能
- [ ] 支持窗口配置模板
- [ ] 任务执行进度显示
- [ ] 窗口性能监控
- [ ] 远程控制支持

### 👥 贡献者

- @minchiehfay - 项目重构和多窗口实现

---

## v1.0.0 - 初始版本

### 功能
- 基础窗口控制
- 图像识别
- 简单任务系统
- Flask Web 界面

---

**更新时间**: 2024-02-12
