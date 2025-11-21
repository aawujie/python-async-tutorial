"""并发下载示例（需要安装 aiohttp）."""

import asyncio
import time
from typing import List, Dict

# 注意：这个示例需要安装 aiohttp
# 安装命令: pip install aiohttp
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    print("警告: aiohttp 未安装，将使用模拟数据")


async def fetch_url_simulated(session, url: str) -> Dict[str, any]:
    """模拟获取 URL（当 aiohttp 不可用时使用）."""
    await asyncio.sleep(1)  # 模拟网络延迟
    return {
        "url": url,
        "status": 200,
        "content_length": len(url) * 10,
        "success": True
    }


async def fetch_url_real(session: aiohttp.ClientSession, url: str) -> Dict[str, any]:
    """实际获取 URL."""
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
            content = await response.text()
            return {
                "url": url,
                "status": response.status,
                "content_length": len(content),
                "success": True
            }
    except Exception as e:
        return {
            "url": url,
            "status": 0,
            "content_length": 0,
            "success": False,
            "error": str(e)
        }


async def fetch_urls_sequential(urls: List[str]) -> List[Dict[str, any]]:
    """顺序获取 URL."""
    if AIOHTTP_AVAILABLE:
        async with aiohttp.ClientSession() as session:
            results = []
            for url in urls:
                result = await fetch_url_real(session, url)
                results.append(result)
            return results
    else:
        # 模拟模式
        session = None
        results = []
        for url in urls:
            result = await fetch_url_simulated(session, url)
            results.append(result)
        return results


async def fetch_urls_concurrent(urls: List[str]) -> List[Dict[str, any]]:
    """并发获取 URL."""
    if AIOHTTP_AVAILABLE:
        async with aiohttp.ClientSession() as session:
            tasks = [fetch_url_real(session, url) for url in urls]
            results = await asyncio.gather(*tasks)
            return results
    else:
        # 模拟模式
        session = None
        tasks = [fetch_url_simulated(session, url) for url in urls]
        results = await asyncio.gather(*tasks)
        return results


async def main():
    """主函数."""
    # 示例 URL（如果 aiohttp 不可用，这些只是字符串）
    urls = [
        "https://www.python.org",
        "https://www.github.com",
        "https://www.stackoverflow.com",
    ]
    
    print("=" * 60)
    print("并发下载示例")
    print("=" * 60)
    
    # 顺序执行
    print("\n1. 顺序执行:")
    start = time.time()
    results_seq = await fetch_urls_sequential(urls)
    elapsed_seq = time.time() - start
    
    for result in results_seq:
        status = "✓" if result["success"] else "✗"
        print(f"  {status} {result['url']}: "
              f"状态={result['status']}, "
              f"大小={result['content_length']} 字节")
    print(f"  总耗时: {elapsed_seq:.2f} 秒")
    
    # 并发执行
    print("\n2. 并发执行:")
    start = time.time()
    results_conc = await fetch_urls_concurrent(urls)
    elapsed_conc = time.time() - start
    
    for result in results_conc:
        status = "✓" if result["success"] else "✗"
        print(f"  {status} {result['url']}: "
              f"状态={result['status']}, "
              f"大小={result['content_length']} 字节")
    print(f"  总耗时: {elapsed_conc:.2f} 秒")
    
    # 性能对比
    if elapsed_seq > 0:
        speedup = elapsed_seq / elapsed_conc
        print(f"\n性能提升: {speedup:.2f}x 倍")
    
    if not AIOHTTP_AVAILABLE:
        print("\n提示: 安装 aiohttp 以使用真实的网络请求:")
        print("  pip install aiohttp")


if __name__ == '__main__':
    asyncio.run(main())
