"""异步迭代器示例."""

import asyncio
import time


async def async_range(n: int):
    """异步生成器."""
    for i in range(n):
        await asyncio.sleep(0.2)
        yield i


class AsyncCounter:
    """异步计数器迭代器."""

    def __init__(self, max_count: int):
        self.max_count = max_count
        self.current = 0

    def __aiter__(self):
        """返回迭代器自身."""
        return self

    async def __anext__(self):
        """获取下一个值."""
        if self.current >= self.max_count:
            raise StopAsyncIteration
        
        await asyncio.sleep(0.2)
        value = self.current
        self.current += 1
        return value


class AsyncFibonacci:
    """异步斐波那契数列生成器."""

    def __init__(self, max_count: int):
        self.max_count = max_count
        self.count = 0
        self.a, self.b = 0, 1

    def __aiter__(self):
        """返回迭代器自身."""
        return self

    async def __anext__(self):
        """获取下一个斐波那契数."""
        if self.count >= self.max_count:
            raise StopAsyncIteration
        
        await asyncio.sleep(0.1)
        value = self.a
        self.a, self.b = self.b, self.a + self.b
        self.count += 1
        return value


async def example_async_generator():
    """示例：异步生成器."""
    print("=== 异步生成器示例 ===")
    
    print("使用 async_range:")
    async for value in async_range(5):
        print(f"  值: {value}")


async def example_async_counter():
    """示例：异步计数器."""
    print("\n=== 异步计数器示例 ===")
    
    print("使用 AsyncCounter:")
    async for value in AsyncCounter(5):
        print(f"  计数: {value}")


async def example_fibonacci():
    """示例：异步斐波那契数列."""
    print("\n=== 异步斐波那契数列示例 ===")
    
    print("前10个斐波那契数:")
    async for fib in AsyncFibonacci(10):
        print(f"  {fib}")


async def example_list_comprehension():
    """示例：异步列表推导式（Python 3.6+ 不支持，需要手动实现）."""
    print("\n=== 手动实现异步列表推导式 ===")
    
    async def async_list(iterable):
        """将异步迭代器转换为列表."""
        result = []
        async for item in iterable:
            result.append(item)
        return result
    
    numbers = await async_list(async_range(5))
    print(f"结果列表: {numbers}")


async def example_early_break():
    """示例：提前退出异步循环."""
    print("\n=== 提前退出异步循环示例 ===")
    
    print("遇到大于3的值时退出:")
    async for value in async_range(10):
        if value > 3:
            print(f"  值 {value} 大于3，退出循环")
            break
        print(f"  值: {value}")


async def main():
    """主函数."""
    await example_async_generator()
    await example_async_counter()
    await example_fibonacci()
    await example_list_comprehension()
    await example_early_break()


if __name__ == '__main__':
    asyncio.run(main())
