import asyncio
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain_mcp_adapters.client import MultiServerMCPClient


def get_playwright_mcp_tools():
    # 下面的代码作用是通过npx把playwright这个mcp服务下载到本地（stdio）,然后本地进行调用
    client = MultiServerMCPClient(
        {
            "playwright": {
                "transport": "stdio",  # 还有http、sse非本地模式
                "command": "npx",
                # Absolute path to your math_server.py file
                "args": ["@playwright/mcp@latest"],
            }
        }
    )
    # 本地调用调试
    tools  = asyncio.run(client.get_tools())
    return tools


# tools  = get_playwright_mcp_tools()
# print(tools)


# 如何使用下载的mcp
load_dotenv()
ds_llm =  ChatDeepSeek(
    model="deepseek-v4-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=os.getenv('deepseek_api_key'),
    # other params...
)

agent = create_agent(
    model= ds_llm,
    tools=get_playwright_mcp_tools(),
    system_prompt='you are a helpful assistant'
)

async def main():

    async for item in agent.astream(
        {'messages':[{'role':'user', 'content':'帮我打开 https://www.saucedemo.com/ 这个网页，并用正确的用户名和密码登录'}]}
    ):
        print(item, end='',flush=True )

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
