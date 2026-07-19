# FastAPI RAG Chat Agent

一个基于 FastAPI、MySQL 和 OpenAI Responses API 的 AI 学习助手。

项目支持聊天记录保存、TXT 文档上传与切分、知识库检索，以及由大模型自主选择工具的 Agent Tool Calling。

## 功能

- 保存用户与 AI 的聊天记录到 MySQL
- 查询指定用户的聊天历史
- 上传 TXT 文档并切分为 Chunk 保存到知识库
- 根据关键词检索知识库文档
- 根据检索文档生成 RAG 回答
- 统计用户学习记录和聊天数量
- 使用 OpenAI Responses API 实现真实 Tool Calling
- Agent 可自主选择：
  - 查询学习记录统计
  - 查询知识库

## 技术栈

- Python
- FastAPI
- MySQL
- PyMySQL
- OpenAI Python SDK
- OpenAI-compatible LLM API
- Uvicorn
- uv

## 项目结构

```text
mysql2778/
├── main.py
├── database.py
├── schemas.py
├── services/
│   ├── chat_service.py
│   ├── rag_service.py
│   └── learning_service.py
├── .env
└── README.md