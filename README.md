# Python 异步编程教程

## 目录

1. [简介](#简介)
2. [基础概念](#基础概念)
3. [async/await 语法](#asyncawait-语法)
4. [协程 (Coroutines)](#协程-coroutines)
5. [任务 (Tasks)](#任务-tasks)
6. [并发执行](#并发执行)
7. [异步上下文管理器](#异步上下文管理器)
8. [异步迭代器](#异步迭代器)
9. [实际应用场景](#实际应用场景)
10. [常见陷阱与最佳实践](#常见陷阱与最佳实践)

---

## 简介

Python 的异步编程通过 `asyncio` 模块实现，允许你编写单线程并发代码。异步编程特别适合 I/O 密集型任务，如网络请求、文件操作、数据库查询等。

### 为什么需要异步编程？

- **性能提升**: 在等待 I/O 操作时，可以执行其他任务，而不是阻塞等待
- **资源效率**: 单线程处理多个并发任务，避免线程切换开销
- **可扩展性**: 可以轻松处理大量并发连接

### 同步 vs 异步

**同步代码（阻塞）**:
```python
import time

def fetch_data(url):
    time.sleep(1)  # 模拟网络请求
    return f"Data from {url}"

# 顺序执行，总耗时 3 秒
start = time.time()
result1 = fetch_data("url1")
result2 = fetch_data("url2")
result3 = fetch_data("url3")
print(f"总耗时: {time.time() - start}")  # 约 3 秒
```

**异步代码（非阻塞）**:
```python
import asyncio
import time

async def fetch_data(url):
    await asyncio.sleep(1)  # 模拟网络请求
    return f"Data from {url}"

# 并发执行，总耗时约 1 秒
async def main():
    start = time.time()
    results = await asyncio.gather(
        fetch_data("url1"),
        fetch_data("url2"),
        fetch_data("url3")
    )
    print(f"总耗时: {time.time() - start}")  # 约 1 秒

asyncio.run(main())
```

---

## 基础概念

### 事件循环 (Event Loop)

事件循环是异步编程的核心，它负责调度和执行协程。

```python
import asyncio

# 获取当前事件循环
loop = asyncio.get_event_loop()

# 运行协程直到完成
loop.run_until_complete(coroutine)

# 或者使用更简单的方式
asyncio.run(coroutine)
```

### 协程函数 (Coroutine Function)

使用 `async def` 定义的函数是协程函数，调用它返回一个协程对象。

```python
async def my_coroutine():
    return "Hello"

# 调用协程函数返回协程对象
coro = my_coroutine()
print(type(coro))  # <class 'coroutine'>

# 需要 await 或通过事件循环运行
result = asyncio.run(coro)
```

---

## async/await 语法

### async def

定义异步函数：

```python
async def greet(name: str) -> str:
    await asyncio.sleep(1)  # 模拟异步操作
    return f"Hello, {name}!"
```

### await

等待异步操作完成：

```python
async def main():
    result = await greet("World")
    print(result)
```

**重要规则**:
- `await` 只能在 `async def` 函数内使用
- `await` 会暂停当前协程，直到等待的操作完成
- 在等待期间，事件循环可以执行其他协程

---

## 协程 (Coroutines)

### 基本协程

```python
import asyncio

async def simple_coroutine():
    print("开始执行")
    await asyncio.sleep(1)
    print("执行完成")
    return "结果"

# 运行协程
result = asyncio.run(simple_coroutine())
print(result)
```

### 协程链式调用

```python
async def step1():
    await asyncio.sleep(1)
    return "步骤1完成"

async def step2(data: str):
    await asyncio.sleep(1)
    return f"{data} -> 步骤2完成"

async def main():
    result1 = await step1()
    result2 = await step2(result1)
    print(result2)

asyncio.run(main())
```

---

## 任务 (Tasks)

任务是对协程的进一步封装，用于并发执行多个协程。

### 创建任务

```python
import asyncio

async def fetch_url(url: str) -> str:
    await asyncio.sleep(1)  # 模拟网络请求
    return f"数据来自 {url}"

async def main():
    # 方式1: 使用 create_task
    task1 = asyncio.create_task(fetch_url("url1"))
    task2 = asyncio.create_task(fetch_url("url2"))
    
    # 等待任务完成
    result1 = await task1
    result2 = await task2
    print(result1, result2)

asyncio.run(main())
```

### asyncio.gather()

并发执行多个协程并收集结果：

```python
async def main():
    results = await asyncio.gather(
        fetch_url("url1"),
        fetch_url("url2"),
        fetch_url("url3")
    )
    print(results)  # ['数据来自 url1', '数据来自 url2', '数据来自 url3']

asyncio.run(main())
```

### asyncio.wait_for()

设置超时：

```python
async def slow_operation():
    await asyncio.sleep(5)
    return "完成"

async def main():
    try:
        result = await asyncio.wait_for(slow_operation(), timeout=2.0)
        print(result)
    except asyncio.TimeoutError:
        print("操作超时")

asyncio.run(main())
```

### asyncio.as_completed()

按完成顺序处理结果：

```python
async def fetch_with_delay(url: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"数据来自 {url}"

async def main():
    tasks = [
        fetch_with_delay("url1", 3.0),
        fetch_with_delay("url2", 1.0),
        fetch_with_delay("url3", 2.0),
    ]
    
    for coro in asyncio.as_completed(tasks):
        result = await coro
        print(f"收到结果: {result}")

asyncio.run(main())
# 输出顺序可能是: url2, url3, url1 (按完成时间)
```

---

## 并发执行

### 并发 vs 并行

- **并发 (Concurrency)**: 多个任务交替执行（单线程）
- **并行 (Parallelism)**: 多个任务同时执行（多线程/多进程）

**重要：`asyncio.gather` 实现的是并发，不是并行！**

#### 关键区别

1. **并发（asyncio）**：
   - 单线程，通过事件循环调度
   - 任务交替执行
   - 适合 I/O 密集型任务（网络请求、文件操作等）
   - 在等待 I/O 时，CPU 可以处理其他任务

2. **并行（多线程/多进程）**：
   - 多线程或多进程
   - 任务真正同时执行（需要多核 CPU）
   - 适合 CPU 密集型任务（计算、图像处理等）

#### 示例对比

```python
import asyncio
import time

# CPU 密集型任务
def cpu_task(n):
    # 计算斐波那契数列
    if n <= 1:
        return n
    return cpu_task(n-1) + cpu_task(n-2)

async def async_cpu_task(n):
    return cpu_task(n)  # 仍然是同步的！

# I/O 密集型任务
async def io_task(name, delay):
    await asyncio.sleep(delay)
    return f"{name} 完成"

# ❌ 错误：CPU 密集型任务无法并发
async def wrong_way():
    start = time.time()
    results = await asyncio.gather(
        async_cpu_task(30),
        async_cpu_task(30),
        async_cpu_task(30)
    )
    print(f"耗时: {time.time() - start:.2f} 秒")  # 顺序执行，很慢

# ✅ 正确：I/O 密集型任务可以并发
async def right_way():
    start = time.time()
    results = await asyncio.gather(
        io_task("任务1", 1.0),
        io_task("任务2", 1.0),
        io_task("任务3", 1.0)
    )
    print(f"耗时: {time.time() - start:.2f} 秒")  # 并发执行，约 1 秒

# 💡 解决方案：CPU 密集型任务使用 run_in_executor
async def cpu_task_parallel(n):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, cpu_task, n)
```

异步编程实现的是并发，不是并行。

### 示例：并发下载

```python
import asyncio
import aiohttp
import time

async def fetch_url(session: aiohttp.ClientSession, url: str) -> dict:
    """异步获取 URL 内容."""
    async with session.get(url) as response:
        return {
            "url": url,
            "status": response.status,
            "content_length": len(await response.text())
        }

async def main():
    urls = [
        "https://www.python.org",
        "https://www.github.com",
        "https://www.stackoverflow.com",
    ]
    
    async with aiohttp.ClientSession() as session:
        start = time.time()
        results = await asyncio.gather(
            *[fetch_url(session, url) for url in urls]
        )
        elapsed = time.time() - start
        
        print(f"获取 {len(urls)} 个 URL，耗时: {elapsed:.2f} 秒")
        for result in results:
            print(result)

# 注意: 需要安装 aiohttp: pip install aiohttp
# asyncio.run(main())
```

---

## 异步上下文管理器

使用 `async with` 管理异步资源：

```python
import asyncio

class AsyncResource:
    async def __aenter__(self):
        print("获取资源")
        await asyncio.sleep(0.1)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("释放资源")
        await asyncio.sleep(0.1)

async def main():
    async with AsyncResource() as resource:
        print("使用资源")
        await asyncio.sleep(1)

asyncio.run(main())
```

### 文件操作示例

```python
import aiofiles
import asyncio

async def read_file_async(filename: str) -> str:
    """异步读取文件."""
    async with aiofiles.open(filename, 'r') as f:
        content = await f.read()
    return content

async def write_file_async(filename: str, content: str) -> None:
    """异步写入文件."""
    async with aiofiles.open(filename, 'w') as f:
        await f.write(content)

# 注意: 需要安装 aiofiles: pip install aiofiles
```

---

## 异步迭代器

### 异步生成器

```python
import asyncio

async def async_range(n: int):
    """异步生成器."""
    for i in range(n):
        await asyncio.sleep(0.1)
        yield i

async def main():
    async for value in async_range(5):
        print(value)

asyncio.run(main())
```

### 异步迭代器类

```python
class AsyncCounter:
    def __init__(self, max_count: int):
        self.max_count = max_count
        self.current = 0
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.current >= self.max_count:
            raise StopAsyncIteration
        await asyncio.sleep(0.1)
        self.current += 1
        return self.current - 1

async def main():
    async for value in AsyncCounter(5):
        print(value)

asyncio.run(main())
```

---

## 实际应用场景

### 1. Web 爬虫

```python
import asyncio
import aiohttp
from typing import List

async def fetch_page(session: aiohttp.ClientSession, url: str) -> str:
    """获取网页内容."""
    try:
        async with session.get(url, timeout=5) as response:
            return await response.text()
    except Exception as e:
        print(f"获取 {url} 失败: {e}")
        return ""

async def crawl_urls(urls: List[str]) -> List[str]:
    """并发爬取多个 URL."""
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_page(session, url) for url in urls]
        results = await asyncio.gather(*tasks)
    return results
```

### 2. 数据库操作

```python
import asyncio
import asyncpg

async def fetch_users():
    """异步查询数据库."""
    conn = await asyncpg.connect(
        'postgresql://user:password@localhost/dbname'
    )
    try:
        users = await conn.fetch('SELECT * FROM users')
        return users
    finally:
        await conn.close()

# 注意: 需要安装 asyncpg: pip install asyncpg
```

### 3. WebSocket 服务器

```python
from aiohttp import web
import aiohttp

async def websocket_handler(request):
    """WebSocket 处理器."""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    async for msg in ws:
        if msg.type == aiohttp.WSMsgType.TEXT:
            await ws.send_str(f"Echo: {msg.data}")
        elif msg.type == aiohttp.WSMsgType.ERROR:
            break
    
    return ws

app = web.Application()
app.router.add_get('/ws', websocket_handler)
```

---

## 常见陷阱与最佳实践

### 1. 不要在协程中使用阻塞操作

**错误示例**:
```python
import time

async def bad_example():
    time.sleep(1)  # 阻塞操作！会阻塞整个事件循环
```

**正确示例**:
```python
async def good_example():
    await asyncio.sleep(1)  # 非阻塞操作
```

### 2. 正确使用 asyncio.run()

```python
# 正确
async def main():
    pass

asyncio.run(main())

# 错误（在已有事件循环中）
async def main():
    pass

loop = asyncio.get_event_loop()
loop.run_until_complete(main())  # 可能有问题
```

### 3. 避免创建太多任务

```python
# 不好：创建太多任务可能导致资源耗尽
async def bad():
    tasks = [asyncio.create_task(operation()) for _ in range(10000)]
    await asyncio.gather(*tasks)

# 好：使用信号量限制并发数
async def good():
    semaphore = asyncio.Semaphore(10)  # 最多10个并发
    
    async def bounded_operation():
        async with semaphore:
            return await operation()
    
    tasks = [bounded_operation() for _ in range(10000)]
    await asyncio.gather(*tasks)
```

### 4. 异常处理

```python
async def operation_with_error():
    await asyncio.sleep(1)
    raise ValueError("错误")

async def main():
    try:
        await operation_with_error()
    except ValueError as e:
        print(f"捕获错误: {e}")
    
    # 对于多个任务
    tasks = [
        asyncio.create_task(operation_with_error()),
        asyncio.create_task(operation_with_error()),
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for result in results:
        if isinstance(result, Exception):
            print(f"任务失败: {result}")
        else:
            print(f"任务成功: {result}")
```

### 5. 清理资源

```python
async def main():
    session = aiohttp.ClientSession()
    try:
        # 使用 session
        async with session.get("https://example.com") as response:
            pass
    finally:
        await session.close()
    
    # 或者使用上下文管理器
    async with aiohttp.ClientSession() as session:
        async with session.get("https://example.com") as response:
            pass
```

### 6. 类型提示

```python
from typing import Coroutine, List

async def fetch_data(url: str) -> str:
    await asyncio.sleep(1)
    return f"Data from {url}"

async def process_urls(urls: List[str]) -> List[str]:
    tasks: List[Coroutine] = [fetch_data(url) for url in urls]
    results = await asyncio.gather(*tasks)
    return results
```

---

## 总结

异步编程的核心要点：

1. **理解事件循环**: 它是异步编程的基础
2. **正确使用 async/await**: 只在需要的地方使用
3. **避免阻塞操作**: 使用异步版本的库
4. **合理控制并发**: 使用信号量等机制
5. **正确处理异常**: 确保错误不会导致程序崩溃
6. **清理资源**: 使用上下文管理器或 try/finally

### 推荐学习资源

- [Python asyncio 官方文档](https://docs.python.org/3/library/asyncio.html)
- [Real Python - Async IO 教程](https://realpython.com/async-io-python/)
- [aiohttp 文档](https://docs.aiohttp.org/)

---

## 示例代码

本教程附带完整的示例代码，请查看 `examples/` 目录。
