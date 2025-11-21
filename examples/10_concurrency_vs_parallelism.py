"""并发 vs 并行：asyncio.gather 是真并行吗？."""

import asyncio
import time
import threading
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing


def cpu_intensive_task(n: int) -> int:
    """CPU 密集型任务：计算斐波那契数列."""
    def fibonacci(num: int) -> int:
        if num <= 1:
            return num
        return fibonacci(num - 1) + fibonacci(num - 2)
    
    return fibonacci(n)


async def async_cpu_intensive_task(n: int) -> int:
    """异步版本的 CPU 密集型任务."""
    # 注意：这里没有真正的异步操作，只是包装了同步函数
    return cpu_intensive_task(n)


async def async_io_task(name: str, delay: float) -> str:
    """I/O 密集型任务：模拟网络请求或文件操作."""
    print(f"  [{name}] 开始 I/O 操作")
    await asyncio.sleep(delay)  # 模拟 I/O 等待
    print(f"  [{name}] I/O 操作完成")
    return f"{name} 完成"


async def demonstrate_io_concurrency():
    """演示：I/O 密集型任务的并发（看起来像并行）."""
    print("=" * 70)
    print("1. I/O 密集型任务：asyncio.gather 的并发执行")
    print("=" * 70)
    print("说明：I/O 操作时，CPU 空闲，可以处理其他任务")
    print()
    
    start = time.time()
    
    # 并发执行 3 个 I/O 任务
    results = await asyncio.gather(
        async_io_task("任务1", 1.0),
        async_io_task("任务2", 1.0),
        async_io_task("任务3", 1.0)
    )
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：3 个任务各需要 1 秒，但总耗时约 1 秒（并发执行）")
    print("这是因为在等待 I/O 时，CPU 可以处理其他任务\n")


async def demonstrate_cpu_intensive():
    """演示：CPU 密集型任务（asyncio 不会真正并行）."""
    print("=" * 70)
    print("2. CPU 密集型任务：asyncio.gather 不会真正并行")
    print("=" * 70)
    print("说明：CPU 密集型任务会阻塞事件循环，无法并发执行")
    print()
    
    async def cpu_task_with_prints(name: str, n: int):
        """带打印的 CPU 任务."""
        print(f"  [{name}] 开始计算")
        result = await async_cpu_intensive_task(n)
        print(f"  [{name}] 计算完成: {result}")
        return result
    
    start = time.time()
    
    # 尝试并发执行 CPU 密集型任务
    results = await asyncio.gather(
        cpu_task_with_prints("任务1", 30),
        cpu_task_with_prints("任务2", 30),
        cpu_task_with_prints("任务3", 30)
    )
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：任务实际上是顺序执行的，因为 CPU 密集型任务会阻塞事件循环")
    print("这不是真正的并行！\n")


def demonstrate_thread_parallelism():
    """演示：使用线程实现真正的并行（多线程）."""
    print("=" * 70)
    print("3. 使用线程实现真正的并行（多线程）")
    print("=" * 70)
    print("说明：多线程可以在多核 CPU 上真正并行执行")
    print()
    
    def cpu_task(name: str, n: int):
        """CPU 任务."""
        print(f"  [{name}] 开始计算（线程: {threading.current_thread().name}）")
        result = cpu_intensive_task(n)
        print(f"  [{name}] 计算完成: {result}")
        return result
    
    start = time.time()
    
    # 使用线程池并行执行
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(cpu_task, f"任务{i+1}", 30)
            for i in range(3)
        ]
        results = [future.result() for future in futures]
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：多线程可以在多核 CPU 上真正并行执行")
    print(f"CPU 核心数: {multiprocessing.cpu_count()}\n")


def demonstrate_process_parallelism():
    """演示：使用进程实现真正的并行（多进程）."""
    print("=" * 70)
    print("4. 使用进程实现真正的并行（多进程）")
    print("=" * 70)
    print("说明：多进程可以在多核 CPU 上真正并行执行，且不受 GIL 限制")
    print()
    
    start = time.time()
    
    # 使用进程池并行执行
    with ProcessPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(cpu_intensive_task, 30)
            for _ in range(3)
        ]
        results = [future.result() for future in futures]
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：多进程可以在多核 CPU 上真正并行执行")
    print("不受 Python GIL（全局解释器锁）的限制\n")


async def demonstrate_mixed_tasks():
    """演示：混合 CPU 和 I/O 任务."""
    print("=" * 70)
    print("5. 混合 CPU 和 I/O 任务")
    print("=" * 70)
    print("说明：I/O 任务可以并发，但 CPU 任务会阻塞")
    print()
    
    async def mixed_task(name: str, is_cpu: bool):
        """混合任务."""
        if is_cpu:
            print(f"  [{name}] 开始 CPU 密集型任务")
            result = await async_cpu_intensive_task(30)
            print(f"  [{name}] CPU 任务完成")
            return result
        else:
            print(f"  [{name}] 开始 I/O 任务")
            await asyncio.sleep(1)
            print(f"  [{name}] I/O 任务完成")
            return f"{name} I/O 完成"
    
    start = time.time()
    
    results = await asyncio.gather(
        mixed_task("任务1", is_cpu=True),
        mixed_task("任务2", is_cpu=False),
        mixed_task("任务3", is_cpu=False),
    )
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：CPU 任务会阻塞，I/O 任务可以并发\n")


async def demonstrate_event_loop_blocking():
    """演示：事件循环被阻塞的情况."""
    print("=" * 70)
    print("6. 事件循环被阻塞的演示")
    print("=" * 70)
    print("说明：CPU 密集型任务会阻塞事件循环，导致无法并发")
    print()
    
    async def blocking_task(name: str):
        """阻塞任务."""
        print(f"  [{name}] 开始（时间: {time.time():.2f}）")
        # CPU 密集型操作
        sum(range(10000000))
        print(f"  [{name}] 完成（时间: {time.time():.2f}）")
        return f"{name} 完成"
    
    async def non_blocking_task(name: str):
        """非阻塞任务."""
        print(f"  [{name}] 开始（时间: {time.time():.2f}）")
        await asyncio.sleep(0.1)
        print(f"  [{name}] 完成（时间: {time.time():.2f}）")
        return f"{name} 完成"
    
    print("执行阻塞任务（CPU 密集型）:")
    start = time.time()
    await asyncio.gather(
        blocking_task("阻塞任务1"),
        blocking_task("阻塞任务2"),
    )
    elapsed1 = time.time() - start
    print(f"总耗时: {elapsed1:.2f} 秒（顺序执行）\n")
    
    print("执行非阻塞任务（I/O 密集型）:")
    start = time.time()
    await asyncio.gather(
        non_blocking_task("I/O任务1"),
        non_blocking_task("I/O任务2"),
    )
    elapsed2 = time.time() - start
    print(f"总耗时: {elapsed2:.2f} 秒（并发执行）\n")


async def demonstrate_run_in_executor():
    """演示：使用 run_in_executor 在 asyncio 中实现并行."""
    print("=" * 70)
    print("7. 在 asyncio 中使用 run_in_executor 实现并行")
    print("=" * 70)
    print("说明：可以将 CPU 密集型任务放到线程池/进程池中执行")
    print()
    
    async def cpu_task_parallel(name: str, n: int):
        """使用线程池执行 CPU 任务."""
        print(f"  [{name}] 开始计算")
        # 在线程池中执行 CPU 密集型任务
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,  # None 表示使用默认线程池
            cpu_intensive_task,
            n
        )
        print(f"  [{name}] 计算完成: {result}")
        return result
    
    start = time.time()
    
    # 现在可以真正并行执行了
    results = await asyncio.gather(
        cpu_task_parallel("任务1", 30),
        cpu_task_parallel("任务2", 30),
        cpu_task_parallel("任务3", 30)
    )
    
    elapsed = time.time() - start
    
    print(f"\n结果: {results}")
    print(f"总耗时: {elapsed:.2f} 秒")
    print("注意：使用 run_in_executor 后，CPU 任务可以在线程池中并行执行\n")


async def main():
    """主函数."""
    await demonstrate_io_concurrency()
    await demonstrate_cpu_intensive()
    demonstrate_thread_parallelism()
    demonstrate_process_parallelism()
    await demonstrate_mixed_tasks()
    await demonstrate_event_loop_blocking()
    await demonstrate_run_in_executor()
    
    print("=" * 70)
    print("总结")
    print("=" * 70)
    print("""
关键区别：

1. **并发 (Concurrency)**：
   - 多个任务交替执行（单线程）
   - asyncio.gather 实现的是并发
   - 适合 I/O 密集型任务
   - 在等待 I/O 时，CPU 可以处理其他任务

2. **并行 (Parallelism)**：
   - 多个任务同时执行（多线程/多进程）
   - 需要多核 CPU
   - 适合 CPU 密集型任务
   - 使用 ThreadPoolExecutor 或 ProcessPoolExecutor

3. **asyncio.gather 的行为**：
   - ✅ I/O 密集型任务：可以并发执行（看起来像并行）
   - ❌ CPU 密集型任务：会阻塞事件循环，无法并发
   - 💡 解决方案：使用 loop.run_in_executor() 将 CPU 任务放到线程池/进程池

4. **Python 的 GIL (全局解释器锁)**：
   - 限制了多线程的并行能力（CPU 密集型任务）
   - 多进程不受 GIL 限制
   - I/O 操作会释放 GIL，所以 I/O 密集型任务可以并发

5. **最佳实践**：
   - I/O 密集型 → 使用 asyncio
   - CPU 密集型 → 使用多进程（ProcessPoolExecutor）
   - 混合任务 → asyncio + run_in_executor
    """)


if __name__ == '__main__':
    asyncio.run(main())
