"""基础协程示例."""

import asyncio
import time


async def greet(name: str) -> str:
    """异步问候函数."""
    await asyncio.sleep(1)  # 模拟异步操作
    return f"Hello, {name}!"


async def main():
    """主函数."""
    print("开始执行")
    print("=" * 50)
    
    # 顺序执行：使用 await 会等待前一个任务完成后再执行下一个
    # 因此两个任务不是同时执行的，总耗时 = 任务1耗时 + 任务2耗时
    print("\n【顺序执行】")
    print("注意：两个任务不是同时执行的，会依次等待完成")
    start = time.time()
    print("开始执行 greet('Alice')...")
    result1 = await greet("Alice")
    print("greet('Alice') 完成，开始执行 greet('Bob')...")
    result2 = await greet("Bob")
    print("greet('Bob') 完成")
    elapsed = time.time() - start
    
    print(result1)
    print(result2)
    print(f"顺序执行耗时: {elapsed:.2f} 秒（约等于 2 秒，因为两个任务依次执行）")
    
    print("\n" + "=" * 50)
    
    # 并发执行：asyncio.gather() 会同时启动所有任务
    # 因此多个任务同时执行，总耗时 ≈ 最长任务的耗时
    print("\n【并发执行】")
    print("注意：三个任务同时启动，并发执行")
    start = time.time()
    print("同时启动三个 greet 任务...")
    results = await asyncio.gather(
        greet("Charlie"),
        greet("David"),
        greet("Eve")
    )
    print("所有任务完成")
    elapsed = time.time() - start
    
    for result in results:
        print(result)
    print(f"并发执行耗时: {elapsed:.2f} 秒（约等于 1 秒，因为任务同时执行）")


if __name__ == '__main__':
    asyncio.run(main())
