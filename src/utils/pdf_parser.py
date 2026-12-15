#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
@author: kun
@created: 2026/8/18
@description: PDF 文档处理器：解析 base64 PDF 数据，返回完整 Markdown 内容（含图片视觉解析）
"""
import base64
import binascii
import hashlib
import logging
import os
import re
import threading
from collections import OrderedDict
from typing import Literal

from dotenv import load_dotenv
from langchain_community.document_loaders.parsers import LLMImageBlobParser
from langchain_core.documents.base import Blob
from langchain_openai import ChatOpenAI
from langchain_pymupdf4llm import PyMuPDF4LLMParser

load_dotenv()

logger = logging.getLogger(__name__)

# pymupdf4llm 会把渲染尺寸约 1.8 倍的图片写入临时文件，排版碎片（线条、装饰）写入后约 11x7~24x11，
# 低于 32px 的图片无信息价值且浪费 VL 调用，直接跳过
MIN_IMAGE_SIZE = 32

_EMPTY_IMAGE_PATTERN = re.compile(r"!\[]\(#\)\s*\n?")


def _clean_empty_image_marks(text: str) -> str:
    """移除跳过图片后遗留的空图片占位符，并压缩多余空行。"""
    text = _EMPTY_IMAGE_PATTERN.sub("", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# 按文件内容（SHA-256）+ 解析模式缓存解析结果，重复上传同一文件时不再解析
_MAX_CACHE_ENTRIES = 32
_cache: "OrderedDict[tuple[str, str], str]" = OrderedDict()
_cache_lock = threading.Lock()


def _cache_get(key: tuple[str, str]) -> str | None:
    with _cache_lock:
        if key not in _cache:
            return None
        _cache.move_to_end(key)
        return _cache[key]


def _cache_set(key: tuple[str, str], value: str) -> None:
    with _cache_lock:
        _cache[key] = value
        _cache.move_to_end(key)
        while len(_cache) > _MAX_CACHE_ENTRIES:
            _cache.popitem(last=False)

IMAGE_DESCRIPTION_PROMPT = (
    "你是一个专业的文档图像解析助手，负责为 PDF 文档中的图片生成高质量的文本描述，"
    "该描述将用于后续的文档检索与问答。请严格完成以下分析：\n"
    "1. 整体内容：判断图片类型（如界面原型图、流程图、架构图、表格、截图、照片等），"
    "并详细描述图片展示的主要内容。\n"
    "2. 文字提取：完整提取图片中出现的所有文字，包括标题、按钮文案、表格内容、注释等，"
    "不得遗漏或概括。\n"
    "3. 结构信息：如果是表格，逐行逐列描述；如果是流程图，按节点和箭头方向描述流程；"
    "如果是界面图，按区域（顶部导航、主体、底部等）描述布局和交互元素。\n"
    "4. 关键细节：记录颜色、状态标识、数字、日期等对理解文档有意义的细节。\n"
    "要求：使用与原文一致的语言（中文内容用中文描述）；输出为 markdown 格式，"
    "不要输出任何解释性文字，不要用代码块包裹。"
)


class SafeImageBlobParser(LLMImageBlobParser):
    """过滤过小图片，并对单张解析失败做隔离，避免整篇文档解析中断。"""

    def _analyze_image(self, img) -> str:
        if img.width < MIN_IMAGE_SIZE or img.height < MIN_IMAGE_SIZE:
            return ""
        try:
            return super()._analyze_image(img)
        except Exception as e:
            logger.warning("图片解析失败，已跳过: %s", e)
            return ""


def _build_parser(mode: Literal["single", "page"] = "single") -> PyMuPDF4LLMParser:
    return PyMuPDF4LLMParser(
        mode=mode,
        table_strategy="lines",
        extract_images=True,
        images_parser=SafeImageBlobParser(
            model=ChatOpenAI(
                model="qwen-vl-max",
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                api_key=os.getenv("DASHSCOPE_API_KEY"),
            ),
            prompt=IMAGE_DESCRIPTION_PROMPT,
        ),
    )


def parse_pdf_base64(pdf_base64: str, mode: Literal["single", "page"] = "page") -> str:
    """解析 base64 编码的 PDF 数据，返回完整的 Markdown 内容。

    Args:
        pdf_base64: base64 编码的 PDF 数据，支持带 data URL 前缀（data:application/pdf;base64,...）
        mode: 解析模式，"page" 返回按页拼接的内容，"single" 返回整篇连续内容
    """
    if pdf_base64.startswith("data:"):
        pdf_base64 = pdf_base64.split(",", 1)[1]
    try:
        pdf_bytes = base64.b64decode(pdf_base64, validate=True)
    except (binascii.Error, ValueError) as e:
        raise ValueError(f"无效的 base64 PDF 数据: {e}") from e
    if not pdf_bytes:
        raise ValueError("PDF 数据为空")

    cache_key = (hashlib.sha256(pdf_bytes).hexdigest(), mode)
    cached = _cache_get(cache_key)
    if cached is not None:
        logger.info("命中缓存，跳过解析: %s", cache_key[0][:16])
        return cached

    parser = _build_parser(mode=mode)
    docs = list(parser.lazy_parse(Blob.from_data(pdf_bytes, mime_type="application/pdf")))
    if not docs:
        return ""

    if mode == "single":
        result = _clean_empty_image_marks(docs[0].page_content)
    else:
        result = _clean_empty_image_marks(
            "\n\n".join(f"--- 第 {i + 1} 页 ---\n{doc.page_content}" for i, doc in enumerate(docs))
        )
    _cache_set(cache_key, result)
    return result
