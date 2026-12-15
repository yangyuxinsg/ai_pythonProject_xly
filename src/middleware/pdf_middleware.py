#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
@author: kun
@created: 2026/8/18
@description: PDF 文件解析中间件：提取消息中的 base64 PDF 数据，解析后追加到 SystemMessage
"""
import asyncio
from typing import Any

from langchain.agents.middleware import AgentMiddleware, AgentState
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.messages.utils import RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.runtime import Runtime

from src.utils.pdf_parser import parse_pdf_base64

PDF_MIME_TYPES = ("application/pdf", "application/x-pdf", "pdf")


class PdfFileParsingMiddleware(AgentMiddleware):
    """将消息中的 base64 PDF 文件解析为 Markdown 文本，追加到 SystemMessage 中。

    匹配消息中 {'type': 'file', 'mimeType': 'application/pdf', 'data': '<base64>'} 格式的内容块，
    解析后从原消息中移除该块，并把完整文档内容写入 SystemMessage。
    """

    def before_model(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        return self._process(state)

    async def abefore_model(self, state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
        return await asyncio.to_thread(self._process, state)

    def _process(self, state: AgentState) -> dict[str, Any] | None:
        messages = list(state["messages"])
        parsed_parts: list[str] = []
        new_messages: list[Any] = []
        changed = False

        for msg in messages:
            if isinstance(msg, HumanMessage) and isinstance(msg.content, list):
                text_blocks, pdf_parts = self._split_content(msg.content)
                if pdf_parts:
                    changed = True
                    parsed_parts.extend(pdf_parts)
                    new_content = text_blocks or [
                        {"type": "text", "text": "已上传文档，解析内容见系统消息。"}
                    ]
                    new_messages.append(HumanMessage(content=new_content, id=msg.id))
                    continue
            new_messages.append(msg)

        if not changed:
            return None

        doc_content = "\n\n".join(parsed_parts)
        system_msgs, others = self._build_system_messages(messages, new_messages, doc_content)
        return {
            "messages": [
                RemoveMessage(id=REMOVE_ALL_MESSAGES),
                *system_msgs,
                *others,
            ]
        }

    def _split_content(self, content: list[dict]) -> tuple[list[dict], list[str]]:
        """拆分消息内容块，返回 (保留块, PDF 解析结果列表)。"""
        kept: list[dict] = []
        parsed_parts: list[str] = []
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "file":
                kept.append(block)
                continue
            mime = block.get("mimeType") or block.get("mime_type") or ""
            if mime.lower() not in PDF_MIME_TYPES:
                kept.append(block)
                continue
            parsed_parts.append(self._parse_pdf_block(block))
        return kept, parsed_parts

    def _parse_pdf_block(self, block: dict) -> str:
        filename = (block.get("metadata") or {}).get("filename", "未命名")
        try:
            content = parse_pdf_base64(block["data"])
        except Exception as e:
            content = f"[解析失败] {e}"
        return f"## 文件：{filename}\n\n{content}"

    def _build_system_messages(
        self, messages: list[Any], new_messages: list[Any], doc_content: str
    ) -> tuple[list[SystemMessage], list[Any]]:
        doc_text = f"以下是用户上传的 PDF 文档的完整解析内容，请基于这些内容回答用户问题：\n\n{doc_content}"
        existing = next((m for m in messages if isinstance(m, SystemMessage)), None)

        if existing is None:
            return [SystemMessage(content=doc_text)], [
                m for m in new_messages if not isinstance(m, SystemMessage)
            ]

        system_msgs: list[SystemMessage] = []
        if isinstance(existing.content, str):
            system_msgs.append(
                SystemMessage(content=f"{existing.content}\n\n{doc_text}", id=existing.id)
            )
        else:
            # 原系统消息为多模态内容时，独立追加一条文本系统消息
            system_msgs.append(SystemMessage(content=doc_text))
            system_msgs.append(existing)

        others = [m for m in new_messages if not isinstance(m, SystemMessage)]
        return system_msgs, others
