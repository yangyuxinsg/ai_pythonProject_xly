from langchain.agents import create_agent
from langchain_core.tools import tool

from langchain_demo.agent_demo import ds_llm


# 最简单的定义工具的方法
def get_weather(city:str):
    """
    查询某个城市的天气情况
    :param city:  被查询的城市
    :return: 返回指定城市的天气情况
    """
    return f'{city}今天是大晴天'


# 定义智能体
# agent=create_agent(
#     model=ds_llm,
#     # 工具
#     tools=[get_weather],
#     # 系统提示词，给系统假设一个人设：系统是干嘛干嘛的；用户提示词，是给智能体下达的任务：请你帮我干嘛干嘛
#     system_prompt="You are a helpful assistant"
# )

# 真正定义工具的方法
@tool
def add_number(a:int ,b:int)-> int:
    """两个整数相加"""
    return a+b

# tool装饰器方法不能直接调用
# result = add_number(1,2)

# 使用invoke调用
result=add_number.invoke({'a':1,'b':2})
print(result)

print(add_number.name)
print(add_number.description)
print(add_number.args)

# parse_docstring=True表示注释信息也会去解析
@tool(parse_docstring=True)
def get_weather(city:str)-> str:
    # 要使用谷歌注释法来写注释！！！
    """
    查询一个城市的天气情况
    Args:
        city(str):查询城市
    return:
        str:返回查询城市的天气情况
    """
    pass