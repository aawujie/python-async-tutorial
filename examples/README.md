# Python 异步编程示例代码

本目录包含 Python 异步编程的各种示例代码。

## 示例列表

1. **01_basic_coroutine.py** - 基础协程示例
   - 演示基本的 async/await 语法
   - 对比顺序执行和并发执行

2. **02_tasks.py** - 任务 (Tasks) 示例
   - create_task 的使用
   - asyncio.gather() 并发执行
   - asyncio.wait_for() 超时控制
   - asyncio.as_completed() 按完成顺序处理

3. **03_async_context_manager.py** - 异步上下文管理器
   - 自定义异步上下文管理器
   - 资源管理示例
   - 嵌套上下文管理器

4. **04_async_iterator.py** - 异步迭代器
   - 异步生成器
   - 自定义异步迭代器类
   - 异步斐波那契数列示例

5. **05_concurrent_download.py** - 并发下载示例
   - 对比顺序下载和并发下载
   - 性能测试
   - 需要 aiohttp（可选）

6. **06_semaphore_limit.py** - 信号量限制并发
   - 使用 Semaphore 限制并发数
   - 防止创建过多任务
   - 动态调整并发限制

7. **07_error_handling.py** - 异常处理
   - 单个协程的错误处理
   - gather 中的异常处理
   - 超时处理
   - 错误恢复和重试
   - shield 保护任务

8. **08_websocket_server.py** - WebSocket 服务器
   - 简单的 WebSocket 服务器
   - 消息广播
   - 需要 aiohttp

## 运行示例

### 基础示例（不需要额外依赖）

```bash
python examples/01_basic_coroutine.py
python examples/02_tasks.py
python examples/03_async_context_manager.py
python examples/04_async_iterator.py
python examples/06_semaphore_limit.py
python examples/07_error_handling.py
```

### 需要额外依赖的示例

```bash
# 安装依赖
pip install aiohttp

# 运行示例
python examples/05_concurrent_download.py
python examples/08_websocket_server.py
```

## 注意事项

- 所有示例都使用 Python 3.7+ 的语法
- 部分示例需要安装额外的库（如 aiohttp）
- 示例代码包含详细的注释和说明
- 建议按照顺序学习，从简单到复杂
