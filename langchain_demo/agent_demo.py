import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_deepseek import ChatDeepSeek

load_dotenv()
# 定义大模型，大模型就像人的脑，智能体agent就像一个人，调用的工具就像手和脚，deepseek 定制如下----------------------------------------------------
ds_llm =  ChatDeepSeek(
    model="deepseek-v4-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=os.getenv('deepseek_api_key'),
    # other params...
)

# 定义智能体
agent=create_agent(
    model=ds_llm,
    # 工具
    tools=[],
    # 系统提示词，给系统假设一个人设：系统是干嘛干嘛的；用户提示词，是给智能体下达的任务：请你帮我干嘛干嘛
    system_prompt="You are a helpful assistant"
)

result=agent.invoke({
        'messages':[HumanMessage(content='今天揭阳天气如何？')]
    }
)
print(result)