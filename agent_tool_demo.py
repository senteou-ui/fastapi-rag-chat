from langchain_core.tools import tool

# 工具定义
@tool
def search_knowledge_base(keyword: str) -> str:
    """
    根据关键词查询 AI 应用知识库。
    适合查询 RAG、FastAPI、MySQL 等知识。
    """
    knowledge = {
        "rag": "RAG 是检索增强生成，会先检索知识库，再让大模型基于资料回答。",
        "fastapi": "FastAPI 是 Python 的 Web 框架，可以开发 AI 应用接口。",
        "mysql": "MySQL 是关系型数据库，可以保存用户、聊天记录和文档。"
    }

    return knowledge.get(
        keyword.lower(),
        "知识库中没有相关信息。"
    )


print("工具名称：", search_knowledge_base.name)
print("工具说明：", search_knowledge_base.description)

result = search_knowledge_base.invoke({"keyword": "RAG"})

print("工具结果：", result)