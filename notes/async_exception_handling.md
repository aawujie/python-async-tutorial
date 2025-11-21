# 异步异常处理笔记

## 核心区别

异步异常处理与同步异常处理的主要区别在于**异常传播机制**和**任务管理**。

---

## 1. 未捕获的异常会取消任务

### 问题：未 await 的任务异常会被吞掉

```python
async def task():
    raise ValueError("错误")

# ❌ 错误：异常被吞掉，任务被取消
task = asyncio.create_task(task())
# 异常不会显示，任务被静默取消

# ✅ 正确：必须 await 才能捕获异常
task = asyncio.create_task(task())
try:
    await task
except ValueError as e:
    print(f"捕获异常: {e}")
```

### 关键点：
- 创建任务后**必须 await**，否则异常会丢失
- 未 await 的任务如果发生异常，会被静默取消
- 使用 `task.add_done_callback()` 可以处理未 await 的任务异常

---

## 2. asyncio.gather() 的异常处理

### 默认行为：一个异常，全部失败

```python
async def task1():
    raise ValueError("任务1失败")

async def task2():
    return "成功"

# 默认：task1 异常，整个 gather 失败
try:
    results = await asyncio.gather(task1(), task2())
except ValueError as e:
    print(f"捕获异常: {e}")  # 捕获到 task1 的异常
```

### return_exceptions=True：异常作为结果返回

```python
# return_exceptions=True：异常不会传播，作为结果返回
results = await asyncio.gather(
    task1(), 
    task2(), 
    return_exceptions=True
)

# results = [ValueError("任务1失败"), "成功"]
for i, result in enumerate(results):
    if isinstance(result, Exception):
        print(f"任务 {i} 失败: {result}")
    else:
        print(f"任务 {i} 成功: {result}")
```

### 使用场景：
- **默认模式**：需要所有任务都成功
- **return_exceptions=True**：需要部分失败不影响其他任务

---

## 3. 特殊的异常类型

### asyncio.CancelledError

任务被取消时抛出：

```python
async def task():
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print("任务被取消")
        raise  # 必须重新抛出，否则任务不会真正取消

task = asyncio.create_task(task())
await asyncio.sleep(0.1)
task.cancel()  # 取消任务

try:
    await task
except asyncio.CancelledError:
    print("任务已取消")
```

### asyncio.TimeoutError

操作超时时抛出：

```python
try:
    result = await asyncio.wait_for(
        slow_operation(),
        timeout=5.0
    )
except asyncio.TimeoutError:
    print("操作超时")
```

---

## 4. 任务取消需要特殊处理

### 正确处理 CancelledError

```python
async def important_task():
    try:
        # 重要操作
        await do_work()
    except asyncio.CancelledError:
        # 清理资源
        await cleanup()
        raise  # 必须重新抛出

task = asyncio.create_task(important_task())
task.cancel()

try:
    await task
except asyncio.CancelledError:
    print("任务已取消")
```

### 关键点：
- `CancelledError` 必须被重新抛出（`raise`）
- 否则任务不会被真正取消
- 可以在取消前执行清理操作

---

## 5. 异常不会自动传播到事件循环

### 问题：未 await 的任务异常不会显示

```python
async def bad_task():
    raise ValueError("错误")

# ❌ 错误：异常被吞掉，不会显示
asyncio.create_task(bad_task())
await asyncio.sleep(0.1)  # 异常不会出现

# ✅ 正确：必须 await 或添加回调
task = asyncio.create_task(bad_task())

# 方式1：await
try:
    await task
except Exception as e:
    print(f"捕获异常: {e}")

# 方式2：添加回调
def handle_exception(task):
    try:
        task.result()  # 获取结果，如果有异常会抛出
    except Exception as e:
        print(f"任务异常: {e}")

task.add_done_callback(handle_exception)
await asyncio.sleep(0.1)
```

---

## 6. 最佳实践

### ✅ 推荐做法

```python
# 1. 总是 await 创建的任务
task = asyncio.create_task(coroutine())
try:
    result = await task
except Exception as e:
    print(f"任务失败: {e}")

# 2. 使用 gather 时考虑 return_exceptions
results = await asyncio.gather(
    task1(),
    task2(),
    return_exceptions=True  # 根据需求选择
)

# 3. 正确处理 CancelledError
async def task():
    try:
        await do_work()
    except asyncio.CancelledError:
        await cleanup()
        raise

# 4. 使用 try-except 包裹关键代码
async def main():
    try:
        await critical_operation()
    except ValueError as e:
        print(f"值错误: {e}")
    except asyncio.TimeoutError:
        print("操作超时")
    except Exception as e:
        print(f"未知错误: {e}")
```

### ❌ 常见错误

```python
# 1. 创建任务后不 await
asyncio.create_task(bad_task())  # 异常丢失

# 2. 忽略 CancelledError
except asyncio.CancelledError:
    pass  # 错误！任务不会被取消

# 3. gather 时一个失败全部失败（如果不需要）
results = await asyncio.gather(task1(), task2())  # task1 失败，task2 也失败
```

---

## 7. 实际示例

### 示例1：并发下载，部分失败不影响其他

```python
async def download_url(url):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                return await response.text()
    except Exception as e:
        return f"下载失败: {e}"

urls = ['http://example.com/1', 'http://example.com/2']
results = await asyncio.gather(
    *[download_url(url) for url in urls],
    return_exceptions=True
)

for url, result in zip(urls, results):
    if isinstance(result, Exception):
        print(f"{url} 失败: {result}")
    else:
        print(f"{url} 成功")
```

### 示例2：带超时的操作

```python
async def fetch_with_timeout(url, timeout=5):
    try:
        async with asyncio.timeout(timeout):
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    return await response.text()
    except asyncio.TimeoutError:
        return f"请求超时: {url}"
    except Exception as e:
        return f"请求失败: {e}"
```

### 示例3：可取消的任务

```python
async def long_running_task():
    try:
        for i in range(100):
            await asyncio.sleep(0.1)
            print(f"进度: {i}%")
    except asyncio.CancelledError:
        print("任务被取消，清理资源...")
        await cleanup()
        raise

task = asyncio.create_task(long_running_task())
await asyncio.sleep(1)
task.cancel()

try:
    await task
except asyncio.CancelledError:
    print("任务已取消")
```

---

## 总结

### 核心要点：

1. **未 await 的任务异常会丢失** - 必须 await 或添加回调
2. **gather 默认一个失败全部失败** - 使用 `return_exceptions=True` 允许部分失败
3. **CancelledError 必须重新抛出** - 否则任务不会被真正取消
4. **使用 try-except 包裹关键代码** - 正确处理各种异常类型
5. **异步异常不会自动传播** - 需要显式处理

### 记忆口诀：

- 任务必须 await，否则异常会丢失
- gather 默认全失败，return_exceptions 允许部分失败
- CancelledError 要 raise，否则任务不会取消
- 异步异常需显式处理，不会自动传播

---

## 参考

- [Python asyncio 异常处理文档](https://docs.python.org/3/library/asyncio-task.html#task-object)
- [asyncio.gather 文档](https://docs.python.org/3/library/asyncio-task.html#asyncio.gather)
