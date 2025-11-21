# Python 异步编程常见问题

## 1. asyncio.gather 是真并行吗？

**答案：不是！`asyncio.gather` 实现的是并发（concurrency），不是并行（parallelism）。**

### 详细说明

#### 并发 vs 并行

- **并发 (Concurrency)**：
  - 单线程，任务交替执行
  - 通过事件循环调度
  - `asyncio.gather` 实现的是并发
  - 适合 I/O 密集型任务

- **并行 (Parallelism)**：
  - 多线程或多进程
  - 任务真正同时执行（需要多核 CPU）
  - 使用 `ThreadPoolExecutor` 或 `ProcessPoolExecutor`
  - 适合 CPU 密集型任务

#### 为什么 I/O 任务看起来像并行？

```python
import asyncio
import time

async def fetch_url(url):
    await asyncio.sleep(1)  # 模拟网络请求
    return f"数据来自 {url}"

async def main():
    start = time.time()
    results = await asyncio.gather(
        fetch_url("url1"),
        fetch_url("url2"),
        fetch_url("url3")
    )
    print(f"耗时: {time.time() - start:.2f} 秒")  # 约 1 秒，不是 3 秒！
```

**原因**：
- 在等待网络响应时，CPU 空闲
- 事件循环可以切换到其他任务
- 3 个任务在等待 I/O 时"并发"执行
- 但 CPU 在同一时刻只处理一个任务

#### CPU 密集型任务无法并发

```python
import asyncio
import time

def cpu_task(n):
    # CPU 密集型计算
    return sum(range(n))

async def async_cpu_task(n):
    return cpu_task(n)  # 仍然是同步的！

async def main():
    start = time.time()
    results = await asyncio.gather(
        async_cpu_task(10000000),
        async_cpu_task(10000000),
        async_cpu_task(10000000)
    )
    print(f"耗时: {time.time() - start:.2f} 秒")  # 顺序执行，很慢！
```

**原因**：
- CPU 密集型任务会阻塞事件循环
- 无法切换到其他任务
- 实际上是顺序执行的

#### 解决方案：使用 run_in_executor

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

def cpu_task(n):
    return sum(range(n))

async def cpu_task_parallel(n):
    loop = asyncio.get_event_loop()
    # 在线程池中执行，实现真正的并行
    return await loop.run_in_executor(None, cpu_task, n)

async def main():
    start = time.time()
    results = await asyncio.gather(
        cpu_task_parallel(10000000),
        cpu_task_parallel(10000000),
        cpu_task_parallel(10000000)
    )
    print(f"耗时: {time.time() - start:.2f} 秒")  # 并行执行，更快！
```

### 总结

| 特性 | asyncio.gather | 多线程/多进程 |
|------|---------------|--------------|
| 执行方式 | 并发（交替执行） | 并行（同时执行） |
| 线程数 | 单线程 | 多线程/多进程 |
| 适合任务 | I/O 密集型 | CPU 密集型 |
| CPU 使用 | 单核 | 多核 |
| Python GIL | 不受影响 | 多线程受 GIL 限制 |

**记住**：
- ✅ I/O 密集型 → 使用 `asyncio.gather`（并发）
- ✅ CPU 密集型 → 使用 `run_in_executor` + 线程池/进程池（并行）

---

## 2. 执行 async 函数时都得加 await 吗？

**答案：不一定！取决于你的需求。**

### 详细说明

#### 必须加 await 的情况

1. **需要获取返回值**
```python
async def get_data():
    return "数据"

async def main():
    data = await get_data()  # ✅ 必须 await
    print(data)  # "数据"
```

2. **需要等待操作完成**
```python
async def main():
    await asyncio.sleep(1)  # ✅ 必须 await
    print("等待完成")
```

3. **需要顺序执行**
```python
async def main():
    result1 = await task1()  # ✅ 必须 await
    result2 = await task2()  # ✅ 必须 await
```

#### 可以不立即 await 的情况

1. **创建协程对象，稍后并发执行**
```python
async def main():
    # 创建协程对象（不立即执行）
    coro1 = async_function("任务1")
    coro2 = async_function("任务2")
    
    # 稍后用 gather 并发执行
    results = await asyncio.gather(coro1, coro2)
```

2. **使用 create_task 创建任务**
```python
async def main():
    # 任务立即开始执行（不需要立即 await）
    task = asyncio.create_task(async_function("任务"))
    
    # 做其他事情...
    
    # 稍后再 await 获取结果
    result = await task
```

#### 常见错误

```python
# ❌ 错误：忘记 await
result = async_function("任务")
print(result)  # 打印的是协程对象，不是结果！

# ✅ 正确：加上 await
result = await async_function("任务")
print(result)  # 打印实际结果
```

### 记忆法则

- **需要结果或需要等待** → 加 `await`
- **想并发执行** → 先创建协程/任务，最后统一 `await`
- **在同步函数中调用** → 使用 `asyncio.run()`

---

## 3. 什么时候使用 asyncio？

### 适合使用 asyncio 的场景

1. **I/O 密集型任务**
   - 网络请求（HTTP API、WebSocket）
   - 文件操作（读写文件）
   - 数据库查询
   - 消息队列操作

2. **高并发连接**
   - Web 服务器（如 FastAPI、aiohttp）
   - WebSocket 服务器
   - 爬虫（大量 URL）

3. **实时应用**
   - 聊天应用
   - 实时数据流处理
   - 游戏服务器

### 不适合使用 asyncio 的场景

1. **CPU 密集型任务**
   - 图像处理
   - 科学计算
   - 加密解密
   - 视频编码

   **解决方案**：使用多进程（`ProcessPoolExecutor`）

2. **简单的同步代码**
   - 如果代码主要是同步的，不需要异步
   - 过度使用异步会增加复杂性

### 性能对比示例

```python
# I/O 密集型：asyncio 更快
async def fetch_urls_async(urls):
    # 并发执行，快！
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_url(session, url) for url in urls]
        return await asyncio.gather(*tasks)

# CPU 密集型：多进程更快
from concurrent.futures import ProcessPoolExecutor

def process_data(data):
    # CPU 密集型计算
    return heavy_computation(data)

def process_many_parallel(data_list):
    # 并行执行，快！
    with ProcessPoolExecutor() as executor:
        return list(executor.map(process_data, data_list))
```

---

## 4. asyncio 和线程有什么区别？

### 主要区别

| 特性 | asyncio | 线程 |
|------|---------|------|
| **执行模型** | 单线程，事件循环 | 多线程，OS 调度 |
| **适合任务** | I/O 密集型 | I/O 或 CPU 密集型 |
| **内存开销** | 低（协程很轻量） | 高（每个线程约 1MB） |
| **切换开销** | 低（用户态切换） | 高（内核态切换） |
| **并发数量** | 可以轻松处理数万个 | 受限于线程数（通常几百个） |
| **Python GIL** | 不受影响 | 受 GIL 限制（CPU 密集型） |
| **调试难度** | 中等 | 困难（竞态条件、死锁） |

### 选择建议

- **I/O 密集型 + 高并发** → 使用 `asyncio`
- **CPU 密集型** → 使用多进程
- **简单并发（少量任务）** → 可以使用线程

---

## 5. 如何处理 asyncio 中的阻塞操作？

### 问题

在 asyncio 中使用阻塞操作（如 `time.sleep()`、同步文件操作）会阻塞整个事件循环。

### 解决方案

#### 1. 使用异步版本

```python
# ❌ 错误
import time
time.sleep(1)  # 阻塞！

# ✅ 正确
await asyncio.sleep(1)  # 非阻塞
```

#### 2. 使用 run_in_executor

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

def blocking_operation():
    # 阻塞操作
    time.sleep(1)
    return "完成"

async def main():
    loop = asyncio.get_event_loop()
    # 在线程池中执行阻塞操作
    result = await loop.run_in_executor(None, blocking_operation)
    print(result)
```

#### 3. 使用异步库

```python
# ❌ 错误：使用同步库
import requests
response = requests.get("https://example.com")  # 阻塞！

# ✅ 正确：使用异步库
import aiohttp
async with aiohttp.ClientSession() as session:
    async with session.get("https://example.com") as response:
        data = await response.text()  # 非阻塞！
```

---

## 更多问题？

查看完整教程：`README.md`
查看示例代码：`examples/` 目录
