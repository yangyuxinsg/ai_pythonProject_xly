import os
from typing import Type

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool, BaseTool
from langchain_deepseek import ChatDeepSeek
from pydantic import BaseModel
from pydantic.v1 import Field
from zai import ZhipuAiClient

load_dotenv()
client = ZhipuAiClient(api_key=os.getenv('ZHIPU_API_KEY'))


@tool
def weather_search(city: str) -> str:
    """查询一个城市的天气情况

    Args:
        city(str):查询城市

    Returns:
        str:返回查询城市的天气情况
    """
    try:
        search_query=f'{city}今天天气如何'
        response = client.web_search.web_search(
            search_engine="search_pro",
            search_query=search_query,
        )
        if response.search_result:
            return '\n\n'.join([d.content  for d in response.search_result])
    except Exception as e:
        return str(e)

# result=weather_search.invoke({'city':'揭阳'})
# print(result)

# 另外一种以类的形式定义工具------------------------------------------------
# class SearchArgs(BaseModel):
#     city: str = Field(..., description='要查询的城市')
# # 通过BaseTool来定义工具
# class Mytools(BaseTool):
#     name:str  = 'weather_search'
#     description: str = '查询一个城市的天气情况'
#
#     args_schema: Type[BaseModel] = SearchArgs
#
#     # 必须要重写这个函数
#     def _run(self, city:str)->str:
#         try:
#             search_query = f'{city}今天天气如何'
#             response = client.web_search.web_search(
#                 search_engine="search_std",
#                 search_query=search_query,
#             )
#             if response.search_result:
#                 return '\n\n'.join([d.content for d in response.search_result])
#         except  Exception as e:
#             return str(e)
#
# weather_search = Mytools()
# -----------------------------------------------------------------------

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
    # 引入上面写的工具
    tools=[weather_search],
    system_prompt='你是一个天气查询助手，当用户寻问天气时，使用 weather_search 工具查询'
)

result = agent.invoke({'messages':[HumanMessage(content='今天上海的天气的如何？')]})

print(result)

