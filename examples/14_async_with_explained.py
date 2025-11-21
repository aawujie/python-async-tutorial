"""async with 的异步特性详解."""

import asyncio
import time


# ============================================================================
# 1. 异步体现在哪里？
# ============================================================================

class SyncResource:
    """同步资源管理器（对比用）."""

    def __init__(self, name: str):
        self.name = name

    def __enter__(self):
        """同步进入."""
        print(f"  [同步] {self.name} 开始获取资源...")
        time.sleep(0.5)  # 阻塞操作！
        print(f"  [同步] {self.name} 资源已获取")
        return self

    def __exit__(self, *args):
        """同步退出."""
        print(f"  [同步] {self.name} 释放资源...")
        time.sleep(0.5)  # 阻塞操作！
        print(f"  [同步] {self.name} 资源已释放")


class AsyncResource:
    """异步资源管理器."""

    def __init__(self, name: str):
        self.name = name

    async def __aenter__(self):
        """异步进入 - 这里可以 await！"""
        print(f"  [异步] {self.name} 开始获取资源...")
        await asyncio.sleep(0.5)  # 非阻塞！事件循环可以执行其他任务
        print(f"  [异步] {self.name} 资源已获取")
        return self

    async def __aexit__(self, *args):
        """异步退出 - 这里可以 await！"""
        print(f"  [异步] {self.name} 释放资源...")
        await asyncio.sleep(0.5)  # 非阻塞！
        print(f"  [异步] {self.name} 资源已释放")


async def demo_async_vs_sync():
    """演示异步 vs 同步的区别."""
    print("=" * 60)
    print("1. 异步体现在哪里？")
    print("=" * 60)

    print("\n【关键点】")
    print("  1. __aenter__() 和 __aexit__() 是 async 函数")
    print("  2. 可以在这些方法中使用 await（非阻塞）")
    print("  3. 如果不用 async with，会阻塞事件循环\n")

    print("【同步版本】使用 time.sleep（阻塞）：")
    print("  with SyncResource('资源1'):")
    print("      time.sleep(0.5)  # 阻塞整个线程！")
    print("  # 问题：在等待期间，无法执行其他任务\n")

    print("【异步版本】使用 asyncio.sleep（非阻塞）：")
    print("  async with AsyncResource('资源1'):")
    print("      await asyncio.sleep(0.5)  # 非阻塞！事件循环可以执行其他任务")
    print("  # 优势：在等待期间，可以执行其他协程\n")


# ============================================================================
# 2. 实际演示：并发执行
# ============================================================================

async def task_with_sync_resource(task_id: int):
    """使用同步资源（会阻塞）."""
    # 注意：这里不能用 with，因为 SyncResource 不是异步的
    # 如果用了，会阻塞整个事件循环
    print(f"任务 {task_id} 开始（同步方式）")
    time.sleep(1)  # 阻塞！
    print(f"任务 {task_id} 完成")


async def task_with_async_resource(task_id: int):
    """使用异步资源（不阻塞）."""
    async with AsyncResource(f"任务{task_id}"):
        print(f"任务 {task_id} 开始（异步方式）")
        await asyncio.sleep(1)  # 非阻塞！
        print(f"任务 {task_id} 完成")


async def demo_concurrent_execution():
    """演示并发执行的区别."""
    print("\n" + "=" * 60)
    print("2. 并发执行对比")
    print("=" * 60)

    print("\n【同步方式】顺序执行（阻塞）：")
    start = time.time()
    await task_with_sync_resource(1)
    await task_with_sync_resource(2)
    await task_with_sync_resource(3)
    elapsed = time.time() - start
    print(f"总耗时: {elapsed:.2f} 秒（顺序执行，每个任务阻塞 1 秒）\n")

    print("【异步方式】并发执行（非阻塞）：")
    start = time.time()
    await asyncio.gather(
        task_with_async_resource(1),
        task_with_async_resource(2),
        task_with_async_resource(3)
    )
    elapsed = time.time() - start
    print(f"总耗时: {elapsed:.2f} 秒（并发执行，约等于最长任务的时间）\n")


# ============================================================================
# 3. 异步体现在具体操作上
# ============================================================================

class DatabaseConnection:
    """模拟数据库连接（异步版本）."""

    async def __aenter__(self):
        """异步连接数据库."""
        print("  正在连接数据库...")
        await asyncio.sleep(0.3)  # 模拟网络连接（非阻塞）
        print("  数据库连接成功")
        return self

    async def __aexit__(self, *args):
        """异步关闭连接."""
        print("  正在关闭数据库连接...")
        await asyncio.sleep(0.1)  # 模拟网络操作（非阻塞）
        print("  数据库连接已关闭")

    async def query(self, sql: str):
        """执行查询."""
        print(f"  执行查询: {sql}")
        await asyncio.sleep(0.2)  # 模拟数据库查询（非阻塞）
        return f"查询结果: {sql}"


async def demo_database_example():
    """演示数据库操作的异步特性."""
    print("\n" + "=" * 60)
    print("3. 异步体现在具体操作上")
    print("=" * 60)

    print("\n【关键】async with 的异步体现在：")
    print("  - __aenter__() 中的 await asyncio.sleep(0.3)")
    print("  - 在等待连接期间，事件循环可以执行其他任务")
    print("  - 不会阻塞整个程序\n")

    async with DatabaseConnection() as db:
        result1 = await db.query("SELECT * FROM users")
        print(f"  {result1}")
        result2 = await db.query("SELECT * FROM orders")
        print(f"  {result2}")

    print("\n【对比】如果用同步版本：")
    print("  - time.sleep(0.3) 会阻塞整个线程")
    print("  - 无法执行其他任务")
    print("  - 性能差\n")


# ============================================================================
# 4. 如果不用 async with 会怎样？
# ============================================================================

async def demo_without_async_with():
    """演示如果不用 async with 的问题."""
    print("\n" + "=" * 60)
    print("4. 如果不用 async with 会怎样？")
    print("=" * 60)

    print("\n【错误方式】手动调用（会阻塞）：")
    print("""
    resource = AsyncResource('资源')
    await resource.__aenter__()  # 可以，但...
    try:
        # 使用资源
        pass
    finally:
        await resource.__aexit__()  # 必须手动调用
    """)

    print("\n【正确方式】使用 async with（自动管理）：")
    print("""
    async with AsyncResource('资源') as resource:
        # 使用资源
        pass
    # 自动调用 __aexit__，即使发生异常也会清理
    """)

    print("\n【关键区别】")
    print("  1. async with 确保 __aexit__ 一定会被调用（即使异常）")
    print("  2. 代码更简洁，不容易出错")
    print("  3. 异步操作（await）不会阻塞事件循环")


# ============================================================================
# 5. 总结：异步体现在哪里？
# ============================================================================

async def demo_summary():
    """总结异步特性."""
    print("\n" + "=" * 60)
    print("5. 总结：异步体现在哪里？")
    print("=" * 60)

    print("""
    async with 的异步体现在：

    1. 【方法签名】
       - __aenter__() 和 __aexit__() 是 async 函数
       - 可以定义：async def __aenter__(self):

    2. 【可以 await】
       - 在 __aenter__() 中可以使用 await
       - 在 __aexit__() 中可以使用 await
       - 例如：await asyncio.sleep(0.5)

    3. 【非阻塞】
       - await asyncio.sleep() → 非阻塞
       - 事件循环可以执行其他任务
       - 多个 async with 可以并发执行

    4. 【对比同步版本】
       - 同步：time.sleep() → 阻塞整个线程
       - 异步：await asyncio.sleep() → 只暂停当前协程

    5. 【实际应用】
       - 数据库连接（网络 I/O）
       - 文件操作（磁盘 I/O）
       - 锁/信号量（等待资源）
       - 所有需要等待的操作都可以异步化
    """)


async def main():
    """主函数."""
    await demo_async_vs_sync()
    await demo_concurrent_execution()
    await demo_database_example()
    await demo_without_async_with()
    await demo_summary()


if __name__ == '__main__':
    asyncio.run(main())
