"""可以 await 的场景列表."""

import asyncio
import aiohttp
import aiofiles
from typing import List


# ============================================================================
# 可以 await 的对象类型
# ============================================================================

async def demo_awaitable_types():
    """演示可以 await 的对象类型."""
    print("=" * 60)
    print("可以 await 的对象类型")
    print("=" * 60)

    print("""
    1. 协程对象（Coroutine）
       - async def 定义的函数调用后返回的协程对象
       - 例如：await my_async_function()

    2. Task 对象
       - asyncio.create_task() 创建的 Task
       - 例如：await asyncio.create_task(coro)

    3. Future 对象
       - asyncio.Future() 或 asyncio 返回的 Future
       - 例如：await asyncio.sleep(1)

    4. 实现了 __await__ 方法的对象
       - 自定义的可等待对象
    """)


# ============================================================================
# 常用场景列表
# ============================================================================

async def demo_common_scenarios():
    """常用 await 场景."""
    print("\n" + "=" * 60)
    print("常用 await 场景列表")
    print("=" * 60)

    print("\n【1. 时间延迟】")
    print("  await asyncio.sleep(1)  # 等待 1 秒")
    await asyncio.sleep(0.1)  # 示例

    print("\n【2. 网络请求】")
    print("  # 使用 aiohttp")
    print("  async with aiohttp.ClientSession() as session:")
    print("      async with session.get('https://api.example.com') as response:")
    print("          data = await response.json()")
    print("  # 使用 httpx")
    print("  async with httpx.AsyncClient() as client:")
    print("      response = await client.get('https://api.example.com')")

    print("\n【3. 文件操作】")
    print("  # 使用 aiofiles")
    print("  async with aiofiles.open('file.txt', 'r') as f:")
    print("      content = await f.read()")
    print("  # 写入文件")
    print("  async with aiofiles.open('file.txt', 'w') as f:")
    print("      await f.write('content')")

    print("\n【4. 数据库操作】")
    print("  # 使用 asyncpg (PostgreSQL)")
    print("  conn = await asyncpg.connect('postgresql://...')")
    print("  rows = await conn.fetch('SELECT * FROM users')")
    print("  await conn.close()")
    print("  # 使用 aiomysql (MySQL)")
    print("  conn = await aiomysql.connect(...)")
    print("  cur = await conn.cursor()")
    print("  await cur.execute('SELECT * FROM users')")

    print("\n【5. 并发执行多个任务】")
    print("  # gather - 等待所有任务完成")
    print("  results = await asyncio.gather(")
    print("      task1(),")
    print("      task2(),")
    print("      task3()")
    print("  )")
    print("  # wait - 等待任意任务完成")
    print("  done, pending = await asyncio.wait(tasks)")

    print("\n【6. 超时控制】")
    print("  try:")
    print("      result = await asyncio.wait_for(")
    print("          slow_operation(),")
    print("          timeout=5.0")
    print("      )")
    print("  except asyncio.TimeoutError:")
    print("      print('操作超时')")

    print("\n【7. 锁和信号量】")
    print("  lock = asyncio.Lock()")
    print("  async with lock:  # 自动 await acquire/release")
    print("      # 临界区代码")
    print("  semaphore = asyncio.Semaphore(5)")
    print("  async with semaphore:  # 限制并发数")
    print("      # 最多 5 个任务同时执行")

    print("\n【8. 队列操作】")
    print("  queue = asyncio.Queue()")
    print("  await queue.put(item)  # 放入队列")
    print("  item = await queue.get()  # 从队列获取")

    print("\n【9. 事件和条件】")
    print("  event = asyncio.Event()")
    print("  await event.wait()  # 等待事件")
    print("  event.set()  # 设置事件")
    print("  condition = asyncio.Condition()")
    print("  async with condition:")
    print("      await condition.wait()  # 等待条件")

    print("\n【10. 流操作】")
    print("  reader, writer = await asyncio.open_connection('host', port)")
    print("  data = await reader.read(1024)")
    print("  await writer.drain()")
    print("  writer.close()")
    print("  await writer.wait_closed()")

    print("\n【11. 子进程执行】")
    print("  process = await asyncio.create_subprocess_exec(")
    print("      'ls', '-l',")
    print("      stdout=asyncio.subprocess.PIPE")
    print("  )")
    print("  stdout, stderr = await process.communicate()")

    print("\n【12. 异步迭代器】")
    print("  async for item in async_iterator:")
    print("      # 每次迭代都会 await __anext__()")
    print("      print(item)")

    print("\n【13. 异步上下文管理器】")
    print("  async with async_resource() as resource:")
    print("      # 进入时会 await __aenter__()")
    print("      # 退出时会 await __aexit__()")
    print("      await resource.do_something()")

    print("\n【14. 自定义异步函数】")
    print("  async def my_function():")
    print("      await some_async_operation()")
    print("      return 'result'")
    print("  result = await my_function()")


# ============================================================================
# 如何判断是否可以 await
# ============================================================================

def demo_how_to_check():
    """如何判断是否可以 await."""
    print("\n" + "=" * 60)
    print("如何判断是否可以 await？")
    print("=" * 60)

    print("""
    【方法1：看文档/类型提示】
      - 函数返回类型是 Coroutine、Task、Future
      - 文档说明是 async 函数
      - 例如：async def fetch_data() -> str

    【方法2：看函数定义】
      - 函数用 async def 定义 → 可以 await
      - 函数用 def 定义 → 不能 await（除非返回协程）

    【方法3：运行时检查】
      - 有 __await__ 方法 → 可以 await
      - 是协程对象 → 可以 await

    【方法4：经验法则】
      - I/O 操作（网络、文件、数据库）→ 通常有异步版本，可以 await
      - CPU 计算 → 通常不能 await（需要用 run_in_executor）
      - asyncio 模块的函数 → 通常可以 await
    """)


# ============================================================================
# 常用异步库列表
# ============================================================================

def demo_async_libraries():
    """常用异步库列表."""
    print("\n" + "=" * 60)
    print("常用异步库列表")
    print("=" * 60)

    libraries = """
    【网络请求】
      - aiohttp      # HTTP 客户端/服务器
      - httpx        # 现代 HTTP 客户端
      - aiofiles     # 异步文件操作

    【数据库】
      - asyncpg      # PostgreSQL 异步驱动
      - aiomysql     # MySQL 异步驱动
      - motor        # MongoDB 异步驱动
      - databases    # 数据库抽象层

    【Web 框架】
      - FastAPI      # 现代 Web 框架
      - Sanic        # 异步 Web 框架
      - Quart        # Flask 的异步版本

    【消息队列】
      - aioredis     # Redis 异步客户端
      - aio-pika     # RabbitMQ 异步客户端

    【其他】
      - aiohttp      # HTTP 服务器/客户端
      - aioredis     # Redis 客户端
      - aiopg        # PostgreSQL（旧版，推荐 asyncpg）
    """

    print(libraries)


# ============================================================================
# 实际示例
# ============================================================================

async def example_network_request():
    """网络请求示例."""
    print("\n" + "=" * 60)
    print("实际示例：网络请求")
    print("=" * 60)

    print("""
    # 使用 aiohttp
    import aiohttp
    
    async def fetch_data():
        async with aiohttp.ClientSession() as session:
            async with session.get('https://api.example.com/data') as response:
                data = await response.json()  # ← await
                return data
    
    result = await fetch_data()  # ← await
    """)


async def example_file_operation():
    """文件操作示例."""
    print("\n" + "=" * 60)
    print("实际示例：文件操作")
    print("=" * 60)

    print("""
    # 使用 aiofiles
    import aiofiles
    
    async def read_file():
        async with aiofiles.open('data.txt', 'r') as f:
            content = await f.read()  # ← await
            return content
    
    data = await read_file()  # ← await
    """)


async def example_database():
    """数据库操作示例."""
    print("\n" + "=" * 60)
    print("实际示例：数据库操作")
    print("=" * 60)

    print("""
    # 使用 asyncpg (PostgreSQL)
    import asyncpg
    
    async def get_users():
        conn = await asyncpg.connect('postgresql://...')  # ← await
        try:
            rows = await conn.fetch('SELECT * FROM users')  # ← await
            return rows
        finally:
            await conn.close()  # ← await
    
    users = await get_users()  # ← await
    """)


async def example_concurrent_tasks():
    """并发任务示例."""
    print("\n" + "=" * 60)
    print("实际示例：并发执行多个任务")
    print("=" * 60)

    print("""
    async def fetch_url(url):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                return await response.text()
    
    # 并发执行多个请求
    urls = ['http://example.com/1', 'http://example.com/2']
    results = await asyncio.gather(  # ← await
        fetch_url(urls[0]),
        fetch_url(urls[1])
    )
    """)


async def main():
    """主函数."""
    demo_awaitable_types()
    await demo_common_scenarios()
    demo_how_to_check()
    demo_async_libraries()
    await example_network_request()
    await example_file_operation()
    await example_database()
    await example_concurrent_tasks()


if __name__ == '__main__':
    asyncio.run(main())
