# FastAPI RAG Chat

一个使用 FastAPI、MySQL 和大模型 API 实现的基础知识库聊天后端。

## 功能

- 普通 AI 聊天
- 保存和查询聊天记录
- 上传 TXT 文档
- 将长文档切分为 Chunk
- 将知识块保存到 MySQL
- 根据关键词检索知识库
- 基于检索结果生成 RAG 回答

## RAG 流程

```text
上传 TXT
→ 切分 Chunk
→ 保存到 documents 表
→ 检索相关知识块
→ 知识块 + 用户问题发送给大模型
→ 返回回答