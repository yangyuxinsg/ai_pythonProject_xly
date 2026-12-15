import os

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek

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