# langchain与大模型之间的交互

import os

from langchain_ollama import ChatOllama
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_deepseek import ChatDeepSeek

# 加载.env环境变量
load_dotenv()

# 普通写法-------------------------------------------
llm=init_chat_model(
    model='deepseek-v4-flash',
    # model_provider='',
    api_key=os.getenv('deepseek_api_key'),
    base_url='https://api.deepseek.com'
)

print(llm.invoke('请简单介绍下揭阳的历史'))


# 私有化部署模型-----------------------------------------------------
# ollama_llm = ChatOllama(
#     model="qwen2.5:0.5b",
#     base_url='http://180.76.112.43:11434',
#     reasoning=False
#     # other params...
# )
# print(ollama_llm.invoke('请简单的介绍下常州的历史'))


# deepseek 定制----------------------------------------------------
ds_llm =  ChatDeepSeek(
    model="deepseek-v4-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    api_key=os.getenv('deepseek_api_key'),
    # other params...
)
# 没有上下文记忆的问答
print(ds_llm.invoke('请简单介绍下揭阳的历史'))