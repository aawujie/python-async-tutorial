"""任务 (Tasks) 示例."""

import asyncio
import time


async def fetch_data(url: str, delay: float) -> dict:
    """模拟获取数据."""
    await asyncio.sleep(delay)
    return {"url": url, "data": f"数据来自 {url}"}


async def example_create_task():
    """示例：使用 create_task - 创建即执行."""
    print("=== create_task 示例：创建即执行 ===")
    print("\n关键点：create_task() 会立即将协程调度到事件循环并开始执行")
    print("即使不立即 await，任务也会在后台并发执行\n")
    
    start_time = time.time()
    
    # create_task 会立即开始执行任务（不等待 await）
    print(f"[{time.time() - start_time:.2f}s] 创建 task1...")
    task1 = asyncio.create_task(fetch_data("url1", 1.0))
    print(f"[{time.time() - start_time:.2f}s] task1 已创建，立即开始执行（不阻塞）")
    
    print(f"[{time.time() - start_time:.2f}s] 创建 task2...")
    task2 = asyncio.create_task(fetch_data("url2", 2.0))
    print(f"[{time.time() - start_time:.2f}s] task2 已创建，立即开始执行（不阻塞）")
    
    # 此时两个任务都在后台并发执行
    print(f"\n[{time.time() - start_time:.2f}s] 两个任务都在后台执行中...")
    print("（注意：即使我们没有 await，任务也在执行）")
    
    # 做一些其他工作（模拟）
    print("执行一些其他工作...")
    await asyncio.sleep(0.5)
    print(f"[{time.time() - start_time:.2f}s] 其他工作完成")
    
    # 等待任务完成（此时任务可能已经完成或接近完成）
    print(f"\n[{time.time() - start_time:.2f}s] 等待 task1 完成...")
    result1 = await task1
    print(f"[{time.time() - start_time:.2f}s] task1 完成: {result1}")
    
    print(f"[{time.time() - start_time:.2f}s] 等待 task2 完成...")
    result2 = await task2
    print(f"[{time.time() - start_time:.2f}s] task2 完成: {result2}")
    
    total_time = time.time() - start_time
    print(f"\n总耗时: {total_time:.2f} 秒")
    print("注意：总耗时约等于最长任务的耗时（2秒），因为任务并发执行")


async def example_gather():
    """示例：使用 gather."""
    print("\n=== gather 示例 ===")
    
    start = time.time()
    results = await asyncio.gather(
        fetch_data("url1", 1.0),
        fetch_data("url2", 1.5),
        fetch_data("url3", 2.0)
    )
    elapsed = time.time() - start
    
    for result in results:
        print(result)
    print(f"总耗时: {elapsed:.2f} 秒")


async def example_wait_for():
    """示例：使用 wait_for 设置超时."""
    print("\n=== wait_for 超时示例 ===")
    
    async def slow_operation():
        await asyncio.sleep(5)
        return "操作完成"
    
    try:
        result = await asyncio.wait_for(slow_operation(), timeout=2.0)
        print(result)
    except asyncio.TimeoutError:
        print("操作超时！")


async def example_as_completed():
    """示例：使用 as_completed 按完成顺序处理."""
    print("\n=== as_completed 示例 ===")
    
    tasks = [
        fetch_data("url1", 3.0),
        fetch_data("url2", 1.0),
        fetch_data("url3", 2.0),
    ]
    
    print("按完成顺序处理结果:")
    for coro in asyncio.as_completed(tasks):
        result = await coro
        print(f"收到结果: {result}")


async def main():
    """主函数."""
    await example_create_task()
    await example_gather()
    await example_wait_for()
    await example_as_completed()


if __name__ == '__main__':
    asyncio.run(main())
