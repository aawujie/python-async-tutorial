"""使用信号量限制并发数示例."""

import asyncio
import time
from typing import List


async def worker(worker_id: int, semaphore: asyncio.Semaphore) -> str:
    """工作协程，受信号量限制."""
    async with semaphore:
        print(f"  工作器 {worker_id} 开始工作")
        await asyncio.sleep(1)  # 模拟工作
        print(f"  工作器 {worker_id} 完成工作")
        return f"工作器 {worker_id} 的结果"


async def example_without_limit():
    """示例：无并发限制."""
    print("=== 无并发限制（可能创建太多任务） ===")
    
    start = time.time()
    tasks = [worker(i, asyncio.Semaphore(1000)) for i in range(20)]
    results = await asyncio.gather(*tasks)
    elapsed = time.time() - start
    
    print(f"完成 {len(results)} 个任务，耗时: {elapsed:.2f} 秒\n")


async def example_with_semaphore():
    """示例：使用信号量限制并发."""
    print("=== 使用信号量限制并发（最多3个并发） ===")
    
    semaphore = asyncio.Semaphore(3)  # 最多3个并发
    
    start = time.time()
    tasks = [worker(i, semaphore) for i in range(20)]
    results = await asyncio.gather(*tasks)
    elapsed = time.time() - start
    
    print(f"完成 {len(results)} 个任务，耗时: {elapsed:.2f} 秒\n")


async def example_bounded_fetch():
    """示例：限制并发下载数量."""
    print("=== 限制并发下载数量 ===")
    
    async def fetch_url(url: str, semaphore: asyncio.Semaphore) -> dict:
        """获取 URL，受信号量限制."""
        async with semaphore:
            print(f"  开始获取: {url}")
            await asyncio.sleep(1)  # 模拟网络请求
            print(f"  完成获取: {url}")
            return {"url": url, "status": "success"}
    
    urls = [f"https://example.com/page{i}" for i in range(10)]
    semaphore = asyncio.Semaphore(3)  # 最多3个并发下载
    
    start = time.time()
    tasks = [fetch_url(url, semaphore) for url in urls]
    results = await asyncio.gather(*tasks)
    elapsed = time.time() - start
    
    print(f"获取 {len(results)} 个 URL，耗时: {elapsed:.2f} 秒")


async def example_dynamic_semaphore():
    """示例：动态调整信号量."""
    print("\n=== 动态调整信号量 ===")
    
    semaphore = asyncio.Semaphore(2)
    
    async def adaptive_worker(worker_id: int) -> str:
        """自适应工作器."""
        async with semaphore:
            print(f"  工作器 {worker_id} 开始（当前并发限制: {semaphore._value}）")
            await asyncio.sleep(0.5)
            
            # 在某些条件下可以动态调整
            if worker_id == 5:
                # 注意：直接修改 _value 不是推荐做法，这里仅作演示
                print(f"  工作器 {worker_id} 检测到需要调整并发限制")
            
            return f"工作器 {worker_id} 完成"
    
    tasks = [adaptive_worker(i) for i in range(10)]
    results = await asyncio.gather(*tasks)
    print(f"完成 {len(results)} 个任务")


async def main():
    """主函数."""
    await example_without_limit()
    await example_with_semaphore()
    await example_bounded_fetch()
    await example_dynamic_semaphore()


if __name__ == '__main__':
    asyncio.run(main())
