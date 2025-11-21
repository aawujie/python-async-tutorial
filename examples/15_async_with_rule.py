"""async with 使用规则."""

import asyncio


class AsyncContextManager:
    """异步上下文管理器（实现了 __aenter__ 和 __aexit__）."""

    async def __aenter__(self):
        """异步进入."""
        print("  __aenter__ 被调用")
        await asyncio.sleep(0.1)
        return self

    async def __aexit__(self, *args):
        """异步退出."""
        print("  __aexit__ 被调用")
        await asyncio.sleep(0.1)


class SyncContextManager:
    """同步上下文管理器（实现了 __enter__ 和 __exit__）."""

    def __enter__(self):
        """同步进入."""
        print("  __enter__ 被调用")
        return self

    def __exit__(self, *args):
        """同步退出."""
        print("  __exit__ 被调用")


async def demo_rule():
    """演示使用规则."""
    print("=" * 60)
    print("规则：如果类实现了 __aenter__ 和 __aexit__，必须用 async with")
    print("=" * 60)

    print("\n【正确】异步上下文管理器 + async with:")
    print("  async with AsyncContextManager() as obj:")
    print("      pass")
    async with AsyncContextManager() as obj:
        print("  使用中...")
    print("  ✅ 正确：自动调用 __aenter__ 和 __aexit__\n")

    print("【错误】异步上下文管理器 + 普通 with:")
    print("  with AsyncContextManager() as obj:  # ❌ 错误！")
    print("      pass")
    try:
        with AsyncContextManager() as obj:
            pass
    except AttributeError as e:
        print(f"  ❌ 错误：{e}")
        print("  原因：with 调用的是 __enter__，但类只有 __aenter__\n")

    print("【正确】同步上下文管理器 + 普通 with:")
    print("  with SyncContextManager() as obj:")
    print("      pass")
    with SyncContextManager() as obj:
        print("  使用中...")
    print("  ✅ 正确：自动调用 __enter__ 和 __exit__\n")

    print("【错误】同步上下文管理器 + async with:")
    print("  async with SyncContextManager() as obj:  # ❌ 错误！")
    print("      pass")
    try:
        async with SyncContextManager() as obj:
            pass
    except AttributeError as e:
        print(f"  ❌ 错误：{e}")
        print("  原因：async with 调用的是 __aenter__，但类只有 __enter__\n")


async def demo_manual_call():
    """演示手动调用的方式（不推荐）."""
    print("\n" + "=" * 60)
    print("手动调用方式（不推荐）")
    print("=" * 60)

    print("\n【技术上可行，但不推荐】手动调用:")
    print("  obj = AsyncContextManager()")
    print("  await obj.__aenter__()")
    print("  try:")
    print("      # 使用")
    print("  finally:")
    print("      await obj.__aexit__()")

    obj = AsyncContextManager()
    await obj.__aenter__()
    try:
        print("  使用中...")
    finally:
        await obj.__aexit__()

    print("\n  ⚠️ 问题：")
    print("    1. 代码冗长，容易忘记调用 __aexit__")
    print("    2. 如果发生异常，可能不会正确清理")
    print("    3. 不符合 Python 的最佳实践\n")

    print("【推荐】使用 async with:")
    print("  async with AsyncContextManager() as obj:")
    print("      # 使用")
    print("  # 自动清理，即使异常也会调用 __aexit__")


async def demo_summary():
    """总结规则."""
    print("\n" + "=" * 60)
    print("总结")
    print("=" * 60)

    print("""
    【规则】

    1. 如果类实现了 __aenter__ 和 __aexit__
       → 必须用 async with 使用
       → 不能用普通的 with

    2. 如果类实现了 __enter__ 和 __exit__
       → 必须用普通的 with 使用
       → 不能用 async with

    3. 判断方法：
       - 有 __aenter__ → 用 async with
       - 有 __enter__ → 用 with
       - 两者都有 → 优先用 async with（异步版本）

    【记忆方法】
      async 方法 → async with
      普通方法 → with
    """)


async def main():
    """主函数."""
    await demo_rule()
    await demo_manual_call()
    await demo_summary()


if __name__ == '__main__':
    asyncio.run(main())
