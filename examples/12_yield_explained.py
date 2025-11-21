"""yield 关键字详解."""

import asyncio
import time


# ============================================================================
# 1. yield 基础：生成器函数
# ============================================================================

def simple_generator():
    """简单的生成器函数."""
    print("  生成器开始执行")
    yield 1  # 暂停，返回 1
    print("  继续执行")
    yield 2  # 暂停，返回 2
    print("  继续执行")
    yield 3  # 暂停，返回 3
    print("  生成器执行完毕")


def demo_yield_basic():
    """演示 yield 基础."""
    print("=" * 60)
    print("1. yield 基础：生成器函数")
    print("=" * 60)
    print("\n关键点：")
    print("  - 函数中有 yield → 变成生成器函数")
    print("  - 调用生成器函数 → 返回生成器对象（不执行函数体）")
    print("  - 调用 next() → 执行到 yield，暂停，返回值")
    print("  - 再次调用 next() → 从 yield 后继续执行\n")

    print("步骤1: 调用生成器函数（不执行函数体）")
    gen = simple_generator()
    print(f"  生成器对象: {gen}")
    print("  注意：函数体还没有执行！\n")

    print("步骤2: 第一次调用 next()")
    value1 = next(gen)
    print(f"  返回值: {value1}\n")

    print("步骤3: 第二次调用 next()")
    value2 = next(gen)
    print(f"  返回值: {value2}\n")

    print("步骤4: 第三次调用 next()")
    value3 = next(gen)
    print(f"  返回值: {value3}\n")

    print("步骤5: 第四次调用 next()（会抛出 StopIteration）")
    try:
        next(gen)
    except StopIteration:
        print("  生成器已耗尽，抛出 StopIteration\n")


# ============================================================================
# 2. yield vs return
# ============================================================================

def function_with_return():
    """普通函数：使用 return."""
    print("  函数开始执行")
    return [1, 2, 3]  # 立即返回，函数结束
    print("  这行不会执行")


def function_with_yield():
    """生成器函数：使用 yield."""
    print("  生成器开始执行")
    yield 1  # 暂停，返回 1
    print("  继续执行")
    yield 2  # 暂停，返回 2
    print("  继续执行")
    yield 3  # 暂停，返回 3
    print("  生成器执行完毕")


def demo_yield_vs_return():
    """演示 yield vs return."""
    print("\n" + "=" * 60)
    print("2. yield vs return")
    print("=" * 60)

    print("\n【return】一次性返回所有值：")
    result = function_with_return()
    print(f"  返回值: {result}")
    print(f"  类型: {type(result)}")

    print("\n【yield】逐个返回，可以暂停：")
    gen = function_with_yield()
    print(f"  返回对象: {gen}")
    print(f"  类型: {type(gen)}")
    print("  逐个获取值:")
    for value in gen:
        print(f"    {value}")


# ============================================================================
# 3. yield 的状态保存
# ============================================================================

def counter_generator(max_count: int):
    """计数器生成器：演示状态保存."""
    count = 0
    print(f"  生成器初始化，max_count = {max_count}")
    
    while count < max_count:
        print(f"  准备 yield {count}")
        yield count  # 暂停，保存当前状态（count 的值）
        count += 1   # 恢复后继续执行
        print(f"  恢复执行，count = {count}")
    
    print("  循环结束，生成器完成")


def demo_state_preservation():
    """演示 yield 如何保存状态."""
    print("\n" + "=" * 60)
    print("3. yield 的状态保存")
    print("=" * 60)
    print("\n关键点：")
    print("  - yield 暂停时，函数的所有局部变量都被保存")
    print("  - 恢复执行时，从 yield 后继续，变量值保持不变\n")

    gen = counter_generator(3)
    print("\n逐个获取值:")
    for value in gen:
        print(f"  获取到: {value}")
        print("  （注意：生成器的 count 变量被保存了）")


# ============================================================================
# 4. yield 的实际应用：惰性计算
# ============================================================================

def fibonacci_generator(n: int):
    """斐波那契数列生成器."""
    a, b = 0, 1
    count = 0
    while count < n:
        yield a  # 只生成当前值，不生成整个列表
        a, b = b, a + b
        count += 1


def demo_lazy_computation():
    """演示惰性计算."""
    print("\n" + "=" * 60)
    print("4. yield 的实际应用：惰性计算")
    print("=" * 60)
    print("\n优势：")
    print("  - 不需要一次性生成所有值")
    print("  - 节省内存")
    print("  - 可以处理无限序列\n")

    print("生成前 10 个斐波那契数:")
    fib_gen = fibonacci_generator(10)
    for i, value in enumerate(fib_gen, 1):
        print(f"  F({i}) = {value}")

    print("\n对比：如果用列表（需要预先生成所有值）:")
    fib_list = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    print(f"  列表: {fib_list}")
    print("  问题：如果只需要前 3 个，也要生成全部 10 个")


# ============================================================================
# 5. yield from：委托给另一个生成器
# ============================================================================

def generator1():
    """第一个生成器."""
    yield 1
    yield 2


def generator2():
    """第二个生成器."""
    yield 3
    yield 4


def combined_generator():
    """组合生成器：使用 yield from."""
    yield from generator1()  # 委托给 generator1
    yield from generator2()  # 委托给 generator2


def demo_yield_from():
    """演示 yield from."""
    print("\n" + "=" * 60)
    print("5. yield from：委托给另一个生成器")
    print("=" * 60)
    print("\nyield from 的作用：")
    print("  - 将控制权委托给另一个生成器")
    print("  - 等价于：for item in gen: yield item\n")

    gen = combined_generator()
    print("组合生成器的值:")
    for value in gen:
        print(f"  {value}")


# ============================================================================
# 6. 异步生成器：async yield
# ============================================================================

async def async_generator(n: int, delay: float):
    """异步生成器."""
    for i in range(n):
        await asyncio.sleep(delay)  # 异步操作
        yield i  # 异步 yield


async def demo_async_yield():
    """演示异步 yield."""
    print("\n" + "=" * 60)
    print("6. 异步生成器：async yield")
    print("=" * 60)
    print("\n关键点：")
    print("  - async def + yield → 异步生成器")
    print("  - 必须使用 async for 来迭代")
    print("  - 可以在 yield 之间执行异步操作\n")

    print("使用 async for 迭代:")
    start = time.time()
    async for value in async_generator(5, 0.2):
        elapsed = time.time() - start
        print(f"  [{elapsed:.2f}s] 获取到: {value}")


# ============================================================================
# 7. as_completed 中的 yield
# ============================================================================

async def demo_as_completed_yield():
    """演示 as_completed 如何使用 yield."""
    print("\n" + "=" * 60)
    print("7. as_completed 中的 yield（简化版）")
    print("=" * 60)

    async def task(name: str, delay: float) -> str:
        await asyncio.sleep(delay)
        return f"任务 {name}"

    async def simple_as_completed(coros):
        """简化版 as_completed."""
        tasks = [asyncio.create_task(coro) for coro in coros]
        
        while tasks:
            # 等待任意一个任务完成
            done, pending = await asyncio.wait(
                tasks, return_when=asyncio.FIRST_COMPLETED
            )
            
            # yield 完成的任务
            for task_obj in done:
                tasks.remove(task_obj)
                yield task_obj  # 这里 yield，让调用者可以逐个获取

    coros = [
        task("A", 2.0),
        task("B", 0.5),
        task("C", 1.0),
    ]

    print("\n工作流程：")
    print("  1. 创建所有任务（立即开始执行）")
    print("  2. 进入 while 循环")
    print("  3. 等待任意任务完成")
    print("  4. yield 完成的任务 ← 这里暂停，返回给调用者")
    print("  5. 调用者处理任务后，继续下一次循环")
    print("  6. 重复 3-5，直到所有任务完成\n")

    print("执行过程:")
    start = time.time()
    async for completed_task in simple_as_completed(coros):
        result = await completed_task
        elapsed = time.time() - start
        print(f"  [{elapsed:.2f}s] {result}")


# ============================================================================
# 8. yield 的执行流程可视化
# ============================================================================

def visual_yield_demo():
    """可视化 yield 的执行流程."""
    print("\n" + "=" * 60)
    print("8. yield 执行流程可视化")
    print("=" * 60)

    def demo_generator():
        print("    [1] 生成器开始")
        yield "第一个值"
        print("    [2] 继续执行")
        yield "第二个值"
        print("    [3] 继续执行")
        yield "第三个值"
        print("    [4] 生成器结束")

    print("\n执行流程：")
    print("调用 gen = demo_generator()")
    gen = demo_generator()
    print("  → 返回生成器对象，函数体未执行\n")

    print("调用 value1 = next(gen)")
    value1 = next(gen)
    print(f"  → 执行到第一个 yield，返回: {value1}\n")

    print("调用 value2 = next(gen)")
    value2 = next(gen)
    print(f"  → 从第一个 yield 后继续，执行到第二个 yield，返回: {value2}\n")

    print("调用 value3 = next(gen)")
    value3 = next(gen)
    print(f"  → 从第二个 yield 后继续，执行到第三个 yield，返回: {value3}\n")

    print("调用 next(gen)（最后一次）")
    try:
        next(gen)
    except StopIteration:
        print("  → 从第三个 yield 后继续，函数结束，抛出 StopIteration")


async def main():
    """主函数."""
    demo_yield_basic()
    demo_yield_vs_return()
    demo_state_preservation()
    demo_lazy_computation()
    demo_yield_from()
    await demo_async_yield()
    await demo_as_completed_yield()
    visual_yield_demo()


if __name__ == '__main__':
    asyncio.run(main())
