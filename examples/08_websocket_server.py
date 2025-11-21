"""WebSocket 服务器示例（需要安装 aiohttp）."""

import asyncio
import json
from typing import Set

# 注意：这个示例需要安装 aiohttp
# 安装命令: pip install aiohttp
try:
    from aiohttp import web, WSMsgType
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    print("警告: aiohttp 未安装，无法运行 WebSocket 服务器")
    print("安装命令: pip install aiohttp")


# 存储所有连接的 WebSocket
websockets: Set[web.WebSocketResponse] = set()


async def websocket_handler(request: web.Request) -> web.WebSocketResponse:
    """WebSocket 处理器."""
    if not AIOHTTP_AVAILABLE:
        return web.Response(text="aiohttp 未安装", status=500)
    
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    websockets.add(ws)
    print(f"新客户端连接，当前连接数: {len(websockets)}")
    
    # 发送欢迎消息
    await ws.send_str(json.dumps({
        "type": "welcome",
        "message": "欢迎连接到 WebSocket 服务器"
    }))
    
    try:
        async for msg in ws:
            if msg.type == WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                    print(f"收到消息: {data}")
                    
                    # 回显消息
                    response = {
                        "type": "echo",
                        "original": data,
                        "timestamp": asyncio.get_event_loop().time()
                    }
                    await ws.send_str(json.dumps(response))
                    
                    # 广播给所有客户端
                    await broadcast_message({
                        "type": "broadcast",
                        "from": "server",
                        "message": data.get("message", ""),
                        "timestamp": asyncio.get_event_loop().time()
                    }, exclude=ws)
                    
                except json.JSONDecodeError:
                    await ws.send_str(json.dumps({
                        "type": "error",
                        "message": "无效的 JSON 格式"
                    }))
            elif msg.type == WSMsgType.ERROR:
                print(f"WebSocket 错误: {ws.exception()}")
                break
    finally:
        websockets.discard(ws)
        print(f"客户端断开，当前连接数: {len(websockets)}")
    
    return ws


async def broadcast_message(message: dict, exclude: web.WebSocketResponse = None):
    """广播消息给所有连接的客户端."""
    disconnected = set()
    
    for ws in websockets:
        if ws is exclude:
            continue
        
        try:
            await ws.send_str(json.dumps(message))
        except Exception as e:
            print(f"发送消息失败: {e}")
            disconnected.add(ws)
    
    # 清理断开的连接
    websockets.difference_update(disconnected)


async def periodic_broadcast():
    """定期广播消息."""
    counter = 0
    while True:
        await asyncio.sleep(5)
        counter += 1
        await broadcast_message({
            "type": "periodic",
            "message": f"服务器定期消息 #{counter}",
            "timestamp": asyncio.get_event_loop().time()
        })


async def create_app() -> web.Application:
    """创建应用."""
    app = web.Application()
    app.router.add_get('/ws', websocket_handler)
    
    # 添加静态文件服务（可选）
    app.router.add_get('/', lambda request: web.Response(
        text="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>WebSocket 客户端</title>
            <meta charset="utf-8">
        </head>
        <body>
            <h1>WebSocket 客户端测试</h1>
            <div id="messages"></div>
            <input type="text" id="messageInput" placeholder="输入消息">
            <button onclick="sendMessage()">发送</button>
            <button onclick="connect()">连接</button>
            <button onclick="disconnect()">断开</button>
            
            <script>
                let ws = null;
                
                function connect() {
                    ws = new WebSocket('ws://localhost:8080/ws');
                    ws.onmessage = function(event) {
                        const data = JSON.parse(event.data);
                        const messages = document.getElementById('messages');
                        messages.innerHTML += '<p>' + JSON.stringify(data, null, 2) + '</p>';
                    };
                    ws.onopen = function() {
                        console.log('已连接');
                    };
                    ws.onclose = function() {
                        console.log('已断开');
                    };
                }
                
                function sendMessage() {
                    if (ws && ws.readyState === WebSocket.OPEN) {
                        const input = document.getElementById('messageInput');
                        ws.send(JSON.stringify({message: input.value}));
                        input.value = '';
                    }
                }
                
                function disconnect() {
                    if (ws) {
                        ws.close();
                        ws = null;
                    }
                }
            </script>
        </body>
        </html>
        """,
        content_type='text/html'
    ))
    
    return app


async def main():
    """主函数."""
    if not AIOHTTP_AVAILABLE:
        print("无法运行 WebSocket 服务器，aiohttp 未安装")
        return
    
    app = await create_app()
    
    # 启动定期广播任务
    asyncio.create_task(periodic_broadcast())
    
    # 运行服务器
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, 'localhost', 8080)
    await site.start()
    
    print("WebSocket 服务器运行在 ws://localhost:8080/ws")
    print("Web 界面: http://localhost:8080")
    print("按 Ctrl+C 停止服务器")
    
    try:
        await asyncio.Event().wait()  # 永远等待
    except KeyboardInterrupt:
        print("\n正在关闭服务器...")
    finally:
        await runner.cleanup()


if __name__ == '__main__':
    asyncio.run(main())
