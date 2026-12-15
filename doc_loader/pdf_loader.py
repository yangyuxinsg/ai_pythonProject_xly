import os

from dotenv import load_dotenv
from langchain_community.document_loaders.parsers import LLMImageBlobParser
from langchain_openai import ChatOpenAI
from langchain_pymupdf4llm import PyMuPDF4LLMLoader


# 加载比较简单的文档(纯文字)
# loader=PyMuPDF4LLMLoader(
#     "aa.pdf",
#     mode='single'  #page\single
# )
#
# doc=loader.load()
# print(doc)

load_dotenv()

# 使用千问视觉模型解析带图片的pdf，多模态解析
loader = PyMuPDF4LLMLoader(
    "dd.pdf",
    mode="page",
    extract_images=True,
    # 如果文档存在表格，加上table_strategy这个参数
    table_strategy="lines",
    images_parser=LLMImageBlobParser(
        model=ChatOpenAI(model="qwen-vl-max",
                         base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                         api_key=os.getenv("DASHSCOPE_API_KEY"),
        ),
        prompt="""请对图片进行详细描述，按以下要求输出：

1. **图片类型判断**：先说明图片属于哪种类型（照片/截图/图表/流程图/架构图/表格/公式/示意图/其他）。

2. **核心内容描述**：
   - 照片/截图：描述画面中的主体、场景、人物动作、文字内容等关键信息。
   - 图表（柱状图/折线图/饼图等）：说明图表标题、坐标轴含义、数据趋势和关键数据点。
   - 流程图/架构图：描述各节点名称、节点之间的连接关系和整体流程走向。
   - 表格：描述表格的行列结构、表头字段以及关键数据。
   - 公式：准确识别并描述公式的数学含义。

3. **关键细节**：提取图片中所有可见的文字、标注、数字等信息。

4. **总结**：用一句话概括图片的核心含义或传达的信息。

请用中文回答，保持描述准确、结构清晰。"""
    ),
)

docs = loader.load()
print(docs[0].page_content[0:])