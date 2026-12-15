import asyncio
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from langchain_mcp_adapters.client import MultiServerMCPClient


# tavily是类似智谱一样的，有互联网搜索功能的工具
def get_tavily_mcp_tools():
    # 下面的代码作用是通过http远程模式，获取tavily这个mcp
    client = MultiServerMCPClient(
        {
            "playwright": {
                "transport": "http",  # 还有sse非本地模式、stdio本地模式
                "url": "https://mcp.tavily.com/mcp/?tavilyApiKey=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",
            }
        }
    )
    # 调用tavily这个mcp的工具tools,供下面代码使用
    tools  = asyncio.run(client.get_tools())
    return tools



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
    tools=get_tavily_mcp_tools(),
    system_prompt='you are a helpful assistant'
)

async def main():

    async for item in agent.astream(
        {'messages':[{'role':'user', 'content':'2026年足球世界杯冠军是哪个国家？'}]}
    ):
        print(item, end='',flush=True )

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())