import asyncio


from langchain_mcp_adapters.client import MultiServerMCPClient

# 获取远程的mcp服务
client = MultiServerMCPClient(
        {
            # docling是可以自己随便定义的mcp标识
            "docling": {
                "transport": "sse",  # HTTP-based remote server
                # url是mcp_server.py执行后返回的mcp服务链接
                "url": "http://127.0.0.1:8000/sse",
                'sse_read_timeout': 600,
            }
        }
    )


# 获取mcp_server.py自己封装的mcp的工具tools
tools = asyncio.run(client.get_tools())
print(tools)