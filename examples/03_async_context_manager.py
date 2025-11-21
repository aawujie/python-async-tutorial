"""异步上下文管理器示例."""

import asyncio
import time


class AsyncTimer:
    """异步计时器上下文管理器."""

    def __init__(self, name: str):
        self.name = name
        self.start_time = None

    async def __aenter__(self):
        """进入上下文."""
        print(f"[{self.name}] 开始计时")
        self.start_time = time.time()
        await asyncio.sleep(0.1)  # 模拟初始化操作
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """退出上下文."""
        elapsed = time.time() - self.start_time
        print(f"[{self.name}] 耗时: {elapsed:.2f} 秒")
        await asyncio.sleep(0.1)  # 模拟清理操作
        return False  # 不抑制异常


class AsyncResource:
    """模拟异步资源."""

    def __init__(self, resource_id: str):
        self.resource_id = resource_id
        self.acquired = False

    async def acquire(self):
        """获取资源."""
        await asyncio.sleep(0.1)
        self.acquired = True
        print(f"资源 {self.resource_id} 已获取")

    async def release(self):
        """释放资源."""
        await asyncio.sleep(0.1)
        self.acquired = False
        print(f"资源 {self.resource_id} 已释放")

    async def use(self):
        """使用资源."""
        if not self.acquired:
            raise RuntimeError("资源未获取")
        print(f"正在使用资源 {self.resource_id}")
        await asyncio.sleep(0.5)


class AsyncResourceManager:
    """异步资源管理器."""

    def __init__(self, resource_id: str):
        self.resource = AsyncResource(resource_id)

    async def __aenter__(self):
        """进入上下文."""
        await self.resource.acquire()
        return self.resource

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """退出上下文."""
        await self.resource.release()
        return False


async def example_timer():
    """示例：使用计时器."""
    print("=== 计时器示例 ===")
    
    async with AsyncTimer("操作1"):
        await asyncio.sleep(1)
        print("执行操作1")
    
    async with AsyncTimer("操作2"):
        await asyncio.sleep(0.5)
        print("执行操作2")


async def example_resource():
    """示例：使用资源管理器."""
    print("\n=== 资源管理器示例 ===")
    
    async with AsyncResourceManager("resource-1") as resource:
        await resource.use()
        print("操作完成，资源将自动释放")


async def example_nested():
    """示例：嵌套上下文管理器."""
    print("\n=== 嵌套上下文管理器示例 ===")
    
    async with AsyncTimer("外层操作"):
        async with AsyncResourceManager("resource-2") as resource:
            await resource.use()
            async with AsyncTimer("内层操作"):
                await asyncio.sleep(0.2)


async def main():
    """主函数."""
    await example_timer()
    await example_resource()
    await example_nested()


if __name__ == '__main__':
    asyncio.run(main())
