"""迭代器内部机制详解：Python vs C++."""

import asyncio
import time
from typing import AsyncIterator, Iterator


# ============================================================================
# 1. Python 普通迭代器（同步）
# ============================================================================

class SimpleIterator:
    """简单的迭代器实现."""

    def __init__(self, max_count: int):
        self.max_count = max_count
        self.current = 0

    def __iter__(self) -> Iterator[int]:
        """返回迭代器对象本身."""
        return self

    def __next__(self) -> int:
        """每次调用返回下一个值."""
        if self.current >= self.max_count:
            raise StopIteration  # 迭代结束
        self.current += 1
        return self.current


def demo_sync_iterator():
    """演示同步迭代器."""
    print("=" * 60)
    print("1. Python 普通迭代器（同步）")
    print("=" * 60)
    print("\n内部机制：")
    print("  - __iter__(): 返回迭代器对象")
    print("  - __next__(): 每次调用返回下一个值")
    print("  - 抛出 StopIteration 表示迭代结束\n")

    iterator = SimpleIterator(3)
    print("使用 for 循环:")
    for value in iterator:
        print(f"  值: {value}")

    print("\n手动调用（等价于上面的 for 循环）:")
    iterator2 = SimpleIterator(3)
    while True:
        try:
            value = next(iterator2)  # 调用 __next__()
            print(f"  值: {value}")
        except StopIteration:
            break


# ============================================================================
# 2. Python 异步迭代器
# ============================================================================

class SimpleAsyncIterator:
    """简单的异步迭代器实现."""

    def __init__(self, max_count: int, delay: float = 0.5):
        self.max_count = max_count
        self.current = 0
        self.delay = delay

    def __aiter__(self) -> AsyncIterator[int]:
        """返回异步迭代器对象本身."""
        return self

    async def __anext__(self) -> int:
        """每次调用返回下一个值（异步）."""
        if self.current >= self.max_count:
            raise StopAsyncIteration  # 异步迭代结束
        await asyncio.sleep(self.delay)  # 模拟异步操作
        self.current += 1
        return self.current


async def demo_async_iterator():
    """演示异步迭代器."""
    print("\n" + "=" * 60)
    print("2. Python 异步迭代器")
    print("=" * 60)
    print("\n内部机制：")
    print("  - __aiter__(): 返回异步迭代器对象")
    print("  - __anext__(): 每次调用返回下一个值（异步）")
    print("  - 抛出 StopAsyncIteration 表示迭代结束\n")

    async_iterator = SimpleAsyncIterator(3, delay=0.3)
    print("使用 async for 循环:")
    async for value in async_iterator:
        print(f"  值: {value} (时间: {time.time():.2f})")


# ============================================================================
# 3. as_completed 的简化实现原理
# ============================================================================

async def simple_as_completed(coros) -> AsyncIterator:
    """
    简化版的 as_completed 实现原理.

    注意：这是简化版，实际 asyncio.as_completed 更复杂
    """
    # 将所有协程转换为任务
    tasks = [asyncio.create_task(coro) for coro in coros]
    completed_count = 0
    total_count = len(tasks)

    # 按完成顺序逐个 yield
    while completed_count < total_count:
        # 等待任意一个任务完成
        done, pending = await asyncio.wait(
            tasks, return_when=asyncio.FIRST_COMPLETED
        )

        # 返回完成的任务
        for task in done:
            completed_count += 1
            tasks.remove(task)
            yield task  # 按完成顺序 yield


async def demo_as_completed_internals():
    """演示 as_completed 的内部原理."""
    print("\n" + "=" * 60)
    print("3. as_completed 的内部实现原理")
    print("=" * 60)

    async def task(name: str, delay: float) -> str:
        await asyncio.sleep(delay)
        return f"任务 {name} 完成"

    coros = [
        task("A", 3.0),
        task("B", 1.0),
        task("C", 2.0),
    ]

    print("\nas_completed 的工作原理：")
    print("  1. 将所有协程转换为任务（create_task）")
    print("  2. 使用 asyncio.wait(return_when=FIRST_COMPLETED)")
    print("  3. 等待任意一个任务完成")
    print("  4. yield 完成的任务")
    print("  5. 重复步骤 2-4，直到所有任务完成\n")

    print("使用简化版 as_completed:")
    start = time.time()
    async for completed_task in simple_as_completed(coros):
        result = await completed_task
        elapsed = time.time() - start
        print(f"  [{elapsed:.2f}s] {result}")


# ============================================================================
# 4. Python vs C++ 迭代器对比
# ============================================================================

def demo_comparison():
    """Python vs C++ 迭代器对比."""
    print("\n" + "=" * 60)
    print("4. Python vs C++ 迭代器对比")
    print("=" * 60)

    comparison = """
    ┌─────────────────────┬──────────────────────┬─────────────────────┐
    │      特性           │      Python           │       C++           │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 协议/接口           │ __iter__, __next__    │ operator++, *       │
    │                     │ __aiter__, __anext__ │                     │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 结束信号             │ StopIteration        │ 比较迭代器          │
    │                     │ StopAsyncIteration    │ (it != end())       │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 语法糖               │ for x in iter:       │ for (auto x : vec)  │
    │                     │ async for x in iter: │                     │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 内存模型             │ 按需生成（惰性）      │ 通常预分配          │
    │                     │ 不存储所有值          │ 或迭代已有容器       │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 状态                 │ 对象内部状态         │ 迭代器对象状态       │
    │                     │ (self.current)       │ (指针/索引)         │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 异步支持             │ 原生支持             │ C++20 协程          │
    │                     │ (async iterator)     │ (需要编译器支持)     │
    ├─────────────────────┼──────────────────────┼─────────────────────┤
    │ 使用后状态           │ 耗尽后无法重用        │ 可以重置/重用        │
    └─────────────────────┴──────────────────────┴─────────────────────┘

    关键区别：
    
    1. Python 迭代器：
       - 协议基于方法（__iter__, __next__）
       - 使用异常表示结束（StopIteration）
       - 通常是惰性的（按需生成值）
       - 用完后无法重用
    
    2. C++ 迭代器：
       - 协议基于操作符重载（++, *, ==）
       - 使用比较判断结束（it != end()）
       - 通常迭代已有容器
       - 可以重置和重用
    
    3. 共同点：
       - 都提供统一的遍历接口
       - 都支持范围 for 循环语法
       - 都避免暴露底层实现
    """
    print(comparison)


# ============================================================================
# 5. 实际示例：理解 as_completed 的工作流程
# ============================================================================

async def demo_as_completed_workflow():
    """详细演示 as_completed 的工作流程."""
    print("\n" + "=" * 60)
    print("5. as_completed 详细工作流程")
    print("=" * 60)

    async def task(name: str, delay: float) -> str:
        print(f"  [开始] 任务 {name} 开始执行（需要 {delay} 秒）")
        await asyncio.sleep(delay)
        print(f"  [完成] 任务 {name} 完成")
        return f"结果: {name}"

    coros = [
        task("A", 3.0),
        task("B", 1.0),
        task("C", 2.0),
    ]

    print("\n步骤1: 创建所有任务（立即开始执行）")
    tasks = [asyncio.create_task(coro) for coro in coros]
    print("  所有任务已创建并开始执行\n")

    print("步骤2: 进入 for 循环（as_completed 返回异步迭代器）")
    print("步骤3: 每次迭代时：")
    print("  - 等待任意一个任务完成")
    print("  - yield 完成的任务")
    print("  - 继续下一次迭代\n")

    start = time.time()
    iteration = 1
    for coro in asyncio.as_completed(coros):
        elapsed = time.time() - start
        print(f"\n[迭代 {iteration}] [{elapsed:.2f}s] 等待任务完成...")
        result = await coro
        elapsed = time.time() - start
        print(f"[迭代 {iteration}] [{elapsed:.2f}s] 收到: {result}")
        iteration += 1

    print(f"\n所有任务完成，总耗时: {time.time() - start:.2f} 秒")


async def main():
    """主函数."""
    demo_sync_iterator()
    await demo_async_iterator()
    await demo_as_completed_internals()
    demo_comparison()
    await demo_as_completed_workflow()


if __name__ == '__main__':
    asyncio.run(main())
