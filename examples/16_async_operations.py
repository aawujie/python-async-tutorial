"""所有需要加 async 的操作."""

import asyncio


# ============================================================================
# 1. async with - 异步上下文管理器
# ============================================================================

class AsyncContextManager:
    """异步上下文管理器."""

    async def __aenter__(self):
        print("  __aenter__ 被调用")
        await asyncio.sleep(0.1)
        return self

    async def __aexit__(self, *args):
        print("  __aexit__ 被调用")
        await asyncio.sleep(0.1)


# ============================================================================
# 2. async for - 异步迭代器
# ============================================================================

class AsyncIterator:
    """异步迭代器."""

    def __init__(self, max_count: int):
        self.max_count = max_count
        self.current = 0

    def __aiter__(self):
        """返回异步迭代器."""
        return self

    async def __anext__(self):
        """返回下一个值."""
        if self.current >= self.max_count:
            raise StopAsyncIteration
        await asyncio.sleep(0.1)  # 模拟异步操作
        self.current += 1
        return self.current


# ============================================================================
# 3. await - 异步可等待对象
# ============================================================================

class AsyncAwaitable:
    """异步可等待对象."""

    def __await__(self):
        """返回可等待对象."""
        async def _await():
            await asyncio.sleep(0.1)
            return "结果"
        return _await().__await__()


# ============================================================================
# 4. 演示所有需要 async 的操作
# ============================================================================

async def demo_async_with():
    """演示 async with."""
    print("=" * 60)
    print("1. async with - 异步上下文管理器")
    print("=" * 60)
    print("\n规则：类实现了 __aenter__ 和 __aexit__ → 必须用 async with")
    print("\n【正确】")
    print("  async with AsyncContextManager() as obj:")
    print("      pass")
    async with AsyncContextManager() as obj:
        print("  使用中...")
    print("  ✅ 正确\n")

    print("【错误】")
    print("  with AsyncContextManager() as obj:  # ❌ 错误！")
    print("  # 会报错：AttributeError: __enter__\n")


async def demo_async_for():
    """演示 async for."""
    print("\n" + "=" * 60)
    print("2. async for - 异步迭代器")
    print("=" * 60)
    print("\n规则：类实现了 __aiter__ 和 __anext__ → 必须用 async for")
    print("\n【正确】")
    print("  async for value in AsyncIterator(3):")
    print("      print(value)")
    async for value in AsyncIterator(3):
        print(f"  值: {value}")
    print("  ✅ 正确\n")

    print("【错误】")
    print("  for value in AsyncIterator(3):  # ❌ 错误！")
    print("  # 会报错：TypeError: 'AsyncIterator' object is not iterable\n")


async def demo_await():
    """演示 await."""
    print("\n" + "=" * 60)
    print("3. await - 异步可等待对象")
    print("=" * 60)
    print("\n规则：类实现了 __await__ → 必须用 await")
    print("\n【正确】")
    print("  result = await AsyncAwaitable()")
    result = await AsyncAwaitable()
    print(f"  结果: {result}")
    print("  ✅ 正确\n")

    print("【错误】")
    print("  result = AsyncAwaitable()  # ❌ 错误！")
    print("  # 会得到协程对象，而不是结果\n")


# ============================================================================
# 5. 总结：所有需要加 async 的操作
# ============================================================================

async def demo_summary():
    """总结所有需要加 async 的操作."""
    print("\n" + "=" * 60)
    print("总结：所有需要加 async 的操作")
    print("=" * 60)

    print("""
    【需要加 async 的操作】

    1. async with
       - 类实现了 __aenter__ 和 __aexit__
       - 用于异步资源管理
       - 例如：数据库连接、文件操作

    2. async for
       - 类实现了 __aiter__ 和 __anext__
       - 用于异步迭代
       - 例如：异步读取数据流

    3. await
       - 类实现了 __await__（或本身就是协程）
       - 用于等待异步操作完成
       - 例如：网络请求、异步函数调用

    【不需要加 async 的操作】

    1. 普通函数调用
       - 即使函数是 async def，调用时也不加 async
       - 例如：func() 而不是 async func()

    2. 普通属性访问
       - 例如：obj.attribute

    3. 普通方法调用
       - 例如：obj.method()

    【记忆方法】

    async with  → 异步上下文管理器
    async for   → 异步迭代器
    await       → 异步可等待对象

    记住这三个就够了！
    """)


# ============================================================================
# 6. 实际应用示例
# ============================================================================

class AsyncDatabase:
    """模拟异步数据库."""

    async def __aenter__(self):
        print("  连接数据库...")
        await asyncio.sleep(0.2)
        return self

    async def __aexit__(self, *args):
        print("  关闭数据库连接...")
        await asyncio.sleep(0.1)

    async def query(self, sql: str):
        """查询."""
        await asyncio.sleep(0.1)
        return f"查询结果: {sql}"

    async def fetch_all(self):
        """获取所有数据（异步迭代器）."""
        for i in range(3):
            await asyncio.sleep(0.1)
            yield f"数据 {i}"


async def demo_practical_example():
    """实际应用示例."""
    print("\n" + "=" * 60)
    print("实际应用示例")
    print("=" * 60)

    print("\n【示例】使用异步数据库:")
    print("""
    async with AsyncDatabase() as db:          # async with
        result = await db.query("SELECT *")    # await
        async for data in db.fetch_all():      # async for
            print(data)
    """)

    async with AsyncDatabase() as db:
        result = await db.query("SELECT * FROM users")
        print(f"  {result}")
        print("  获取所有数据:")
        async for data in db.fetch_all():
            print(f"    {data}")


async def main():
    """主函数."""
    await demo_async_with()
    await demo_async_for()
    await demo_await()
    await demo_summary()
    await demo_practical_example()


if __name__ == '__main__':
    asyncio.run(main())
