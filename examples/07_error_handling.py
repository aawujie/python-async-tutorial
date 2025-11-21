"""异常处理示例."""

import asyncio
from typing import List, Union


async def operation_success(name: str) -> str:
    """成功操作."""
    await asyncio.sleep(0.1)
    return f"{name} 成功"


async def operation_failure(name: str) -> str:
    """失败操作."""
    await asyncio.sleep(0.1)
    raise ValueError(f"{name} 失败")


async def operation_timeout(name: str) -> str:
    """超时操作."""
    await asyncio.sleep(5)
    return f"{name} 完成"


async def example_single_error():
    """示例：单个协程的错误处理."""
    print("=== 单个协程错误处理 ===")
    
    try:
        result = await operation_failure("操作1")
        print(result)
    except ValueError as e:
        print(f"捕获错误: {e}")


async def example_gather_with_exceptions():
    """示例：gather 中的异常处理."""
    print("\n=== gather 中的异常处理 ===")
    
    # 方式1: 不捕获异常（第一个异常会传播）
    print("方式1: 不捕获异常（会中断）")
    try:
        results = await asyncio.gather(
            operation_success("操作1"),
            operation_failure("操作2"),
            operation_success("操作3")
        )
        print(results)
    except ValueError as e:
        print(f"捕获到错误: {e}")
    
    # 方式2: 使用 return_exceptions=True
    print("\n方式2: 使用 return_exceptions=True")
    results = await asyncio.gather(
        operation_success("操作1"),
        operation_failure("操作2"),
        operation_success("操作3"),
        return_exceptions=True
    )
    
    for i, result in enumerate(results, 1):
        if isinstance(result, Exception):
            print(f"  操作{i}: 失败 - {result}")
        else:
            print(f"  操作{i}: 成功 - {result}")


async def example_timeout_handling():
    """示例：超时处理."""
    print("\n=== 超时处理 ===")
    
    try:
        result = await asyncio.wait_for(
            operation_timeout("长时间操作"),
            timeout=2.0
        )
        print(result)
    except asyncio.TimeoutError:
        print("操作超时！")


async def example_multiple_timeouts():
    """示例：多个操作的超时处理."""
    print("\n=== 多个操作的超时处理 ===")
    
    async def fetch_with_timeout(name: str, delay: float) -> Union[str, Exception]:
        """带超时的获取操作."""
        try:
            async def operation():
                await asyncio.sleep(delay)
                return f"{name} 完成"
            
            return await asyncio.wait_for(operation(), timeout=1.0)
        except asyncio.TimeoutError:
            return TimeoutError(f"{name} 超时")
    
    tasks = [
        fetch_with_timeout("操作1", 0.5),
        fetch_with_timeout("操作2", 1.5),  # 会超时
        fetch_with_timeout("操作3", 0.3),
    ]
    
    results = await asyncio.gather(*tasks)
    for result in results:
        if isinstance(result, Exception):
            print(f"  失败: {result}")
        else:
            print(f"  成功: {result}")


async def example_error_recovery():
    """示例：错误恢复."""
    print("\n=== 错误恢复 ===")
    
    async def operation_with_retry(name: str, max_retries: int = 3) -> str:
        """带重试的操作."""
        for attempt in range(max_retries):
            try:
                if attempt == 0:
                    # 第一次尝试失败
                    raise ValueError(f"{name} 失败")
                await asyncio.sleep(0.1)
                return f"{name} 成功（尝试 {attempt + 1}）"
            except ValueError as e:
                if attempt == max_retries - 1:
                    raise
                print(f"  {name} 尝试 {attempt + 1} 失败，重试...")
                await asyncio.sleep(0.1)
        raise RuntimeError("不应该到达这里")
    
    try:
        result = await operation_with_retry("操作1")
        print(f"  最终结果: {result}")
    except ValueError as e:
        print(f"  最终失败: {e}")


async def example_shield():
    """示例：使用 shield 保护任务."""
    print("\n=== 使用 shield 保护任务 ===")
    
    async def important_task():
        """重要任务."""
        print("  重要任务开始")
        try:
            await asyncio.sleep(2)
            print("  重要任务完成")
            return "重要任务结果"
        except asyncio.CancelledError:
            print("  重要任务被取消")
            raise
    
    async def cancel_after_delay(task, delay: float):
        """延迟后取消任务."""
        await asyncio.sleep(delay)
        task.cancel()
    
    # 不使用 shield
    print("不使用 shield:")
    task1 = asyncio.create_task(important_task())
    cancel_task1 = asyncio.create_task(cancel_after_delay(task1, 0.5))
    
    try:
        result = await task1
        print(f"  结果: {result}")
    except asyncio.CancelledError:
        print("  任务被取消")
    
    await asyncio.sleep(0.1)
    
    # 使用 shield
    print("\n使用 shield:")
    task2 = asyncio.create_task(important_task())
    cancel_task2 = asyncio.create_task(cancel_after_delay(task2, 0.5))
    
    try:
        result = await asyncio.shield(task2)
        print(f"  结果: {result}")
    except asyncio.CancelledError:
        print("  外层被取消，但任务可能仍在运行")
        # 等待任务完成
        try:
            result = await task2
            print(f"  任务最终完成: {result}")
        except asyncio.CancelledError:
            print("  任务也被取消了")


async def main():
    """主函数."""
    await example_single_error()
    await example_gather_with_exceptions()
    await example_timeout_handling()
    await example_multiple_timeouts()
    await example_error_recovery()
    await example_shield()


if __name__ == '__main__':
    asyncio.run(main())
