"""await 使用详解：什么时候需要 await，什么时候不需要."""

import asyncio
import time


async def async_function(name: str) -> str:
    """一个简单的异步函数."""
    print(f"  [{name}] 开始执行")
    await asyncio.sleep(1)
    print(f"  [{name}] 执行完成")
    return f"{name} 的结果"


def demonstrate_call_without_await():
    """演示：调用 async 函数但不加 await."""
    print("=" * 60)
    print("1. 调用 async 函数但不加 await")
    print("=" * 60)
    
    # 注意：这里不在 async 函数内，所以不能使用 await
    coro = async_function("任务1")
    print(f"coro 的类型: {type(coro)}")
    print(f"coro 的值: {coro}")
    print("注意：协程对象被创建了，但还没有执行！")
    print()


async def demonstrate_call_with_await():
    """演示：在 async 函数内调用并加 await."""
    print("=" * 60)
    print("2. 在 async 函数内调用并加 await（顺序执行）")
    print("=" * 60)
    
    start = time.time()
    
    # 加 await：等待执行完成
    result1 = await async_function("任务1")
    print(f"  结果1: {result1}")
    
    result2 = await async_function("任务2")
    print(f"  结果2: {result2}")
    
    elapsed = time.time() - start
    print(f"  总耗时: {elapsed:.2f} 秒（顺序执行）\n")


async def demonstrate_call_without_await_inside():
    """演示：在 async 函数内调用但不加 await."""
    print("=" * 60)
    print("3. 在 async 函数内调用但不加 await（创建协程对象）")
    print("=" * 60)
    
    # 不加 await：只创建协程对象，不执行
    coro1 = async_function("任务1")
    coro2 = async_function("任务2")
    
    print(f"coro1 类型: {type(coro1)}")
    print(f"coro2 类型: {type(coro2)}")
    print("注意：协程对象已创建，但还没有执行！")
    
    # 现在才 await
    print("\n现在开始 await:")
    start = time.time()
    result1 = await coro1
    result2 = await coro2
    elapsed = time.time() - start
    
    print(f"  结果1: {result1}")
    print(f"  结果2: {result2}")
    print(f"  总耗时: {elapsed:.2f} 秒（顺序执行）\n")


async def demonstrate_concurrent_without_immediate_await():
    """演示：并发执行，不立即 await."""
    print("=" * 60)
    print("4. 创建多个协程，然后并发执行（不立即 await）")
    print("=" * 60)
    
    # 创建多个协程对象（不立即 await）
    coro1 = async_function("任务1")
    coro2 = async_function("任务2")
    coro3 = async_function("任务3")
    
    print("已创建 3 个协程对象，但都还没有执行")
    
    # 使用 gather 并发执行
    print("\n使用 asyncio.gather() 并发执行:")
    start = time.time()
    results = await asyncio.gather(coro1, coro2, coro3)
    elapsed = time.time() - start
    
    for result in results:
        print(f"  {result}")
    print(f"  总耗时: {elapsed:.2f} 秒（并发执行）\n")


async def demonstrate_create_task():
    """演示：使用 create_task 创建任务（不立即 await）."""
    print("=" * 60)
    print("5. 使用 create_task 创建任务（任务立即开始执行）")
    print("=" * 60)
    
    # create_task 会立即开始执行任务
    task1 = asyncio.create_task(async_function("任务1"))
    task2 = asyncio.create_task(async_function("任务2"))
    task3 = asyncio.create_task(async_function("任务3"))
    
    print("已创建 3 个任务，它们已经开始并发执行")
    print("（注意：即使我们还没有 await，任务也在执行）")
    
    # 等待所有任务完成
    start = time.time()
    result1 = await task1
    result2 = await task2
    result3 = await task3
    elapsed = time.time() - start
    
    print(f"\n  结果1: {result1}")
    print(f"  结果2: {result2}")
    print(f"  结果3: {result3}")
    print(f"  总耗时: {elapsed:.2f} 秒（并发执行）\n")


async def demonstrate_when_await_required():
    """演示：什么时候必须 await."""
    print("=" * 60)
    print("6. 什么时候必须 await？")
    print("=" * 60)
    
    async def get_data() -> str:
        await asyncio.sleep(0.5)
        return "数据"
    
    # 情况1：需要获取返回值时，必须 await
    print("情况1: 需要获取返回值")
    data = await get_data()  # 必须 await
    print(f"  数据: {data}")
    
    # 情况2：需要等待操作完成时，必须 await
    print("\n情况2: 需要等待操作完成")
    await asyncio.sleep(1)  # 必须 await
    print("  等待完成")
    
    # 情况3：需要顺序执行时，必须 await
    print("\n情况3: 需要顺序执行")
    result1 = await get_data()  # 必须 await
    result2 = await get_data()  # 必须 await
    print(f"  结果1: {result1}, 结果2: {result2}")
    
    # 情况4：不需要立即等待时，可以不 await
    print("\n情况4: 不需要立即等待（创建任务）")
    task = asyncio.create_task(get_data())  # 不 await，任务开始执行
    print("  任务已创建并开始执行")
    result = await task  # 稍后再 await 获取结果
    print(f"  结果: {result}\n")


async def demonstrate_error_without_await():
    """演示：忘记 await 的常见错误."""
    print("=" * 60)
    print("7. 常见错误：忘记 await")
    print("=" * 60)
    
    async def process_data(data: str) -> str:
        await asyncio.sleep(0.1)
        return f"处理后的 {data}"
    
    # 错误示例：忘记 await
    print("错误示例：忘记 await")
    result = process_data("数据")  # 没有 await！
    print(f"result 的类型: {type(result)}")
    print(f"result 的值: {result}")
    print("问题：result 是协程对象，不是实际结果！")
    
    # 正确示例：加上 await
    print("\n正确示例：加上 await")
    result = await process_data("数据")  # 有 await
    print(f"result 的类型: {type(result)}")
    print(f"result 的值: {result}")
    print("正确：result 是实际的结果值\n")


async def demonstrate_sync_context():
    """演示：在同步函数中调用 async 函数."""
    print("=" * 60)
    print("8. 在同步函数中调用 async 函数")
    print("=" * 60)
    
    print("\n【注意】如果已经在异步上下文中，不能使用 asyncio.run()")
    print("因为 asyncio.run() 会创建新的事件循环，而事件循环已经在运行\n")
    
    async def async_task():
        await asyncio.sleep(0.1)
        return "完成"
    
    # 方式1：直接 await（推荐）
    print("方式1: 直接 await（在异步函数中）")
    result = await async_task()
    print(f"  结果: {result}")
    
    # 方式2：创建协程对象，稍后 await
    print("\n方式2: 创建协程对象，稍后 await")
    coro = async_task()
    result = await coro
    print(f"  结果: {result}")
    
    print("\n【补充】如果是在真正的同步函数中（没有事件循环运行）：")
    print("  可以使用 asyncio.run(async_task())")
    print("  但注意：asyncio.run() 不能在已有事件循环中调用\n")


async def main():
    """主函数."""
    # 演示各种情况
    demonstrate_call_without_await()
    await demonstrate_call_with_await()
    await demonstrate_call_without_await_inside()
    await demonstrate_concurrent_without_immediate_await()
    await demonstrate_create_task()
    await demonstrate_when_await_required()
    await demonstrate_error_without_await()
    await demonstrate_sync_context()
    
    print("=" * 60)
    print("总结")
    print("=" * 60)
    print("""
关键点：
1. 调用 async 函数时，返回的是协程对象，不会立即执行
2. 在 async 函数内，如果需要：
   - 获取返回值 → 必须 await
   - 等待操作完成 → 必须 await
   - 顺序执行 → 必须 await
3. 如果不需要立即等待：
   - 可以创建协程对象，稍后用 gather() 并发执行
   - 可以使用 create_task() 创建任务（会立即开始执行）
4. 在同步函数中调用 async 函数：
   - 使用 asyncio.run() 运行
   - 或者创建协程对象，稍后运行
5. 忘记 await 的常见错误：
   - 得到协程对象而不是实际结果
   - 协程不会执行
    """)


if __name__ == '__main__':
    asyncio.run(main())
