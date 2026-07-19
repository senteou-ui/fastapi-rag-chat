from langchain_core.tools import tool


@tool
def search_knowledge_base(keyword: str) -> str:
    """查询 AI 应用知识库中的 RAG、FastAPI、MySQL 等知识。"""
    knowledge = {
        "rag": "RAG 是检索增强生成，会先检索知识库，再根据资料生成回答。",
        "fastapi": "FastAPI 是 Python Web 框架，可以开发 AI 应用接口。",
        "mysql": "MySQL 是关系型数据库，可以保存用户和聊天记录。"
    }

    return knowledge.get(
        keyword.lower(),
        "知识库中没有相关信息。"
    )


@tool
def count_chat_messages(user_id: int) -> str:
    """查询指定用户的聊天记录数量。"""
    demo_count = {
        1: 12,
        2: 5
    }

    count = demo_count.get(user_id, 0)
    return f"用户 {user_id} 有 {count} 条聊天记录。"


def run_agent(question: str, user_id: int):
    question_lower = question.lower()

    if "聊天记录" in question:
        print("Agent 决定调用：count_chat_messages")
        return count_chat_messages.invoke({"user_id": user_id})

    if "rag" in question_lower:
        print("Agent 决定调用：search_knowledge_base")
        return search_knowledge_base.invoke({"keyword": "rag"})

    return "Agent 暂时不知道该调用哪个工具。"


question = "RAG 是什么？"
answer = run_agent(question, user_id=1)

print("最终回答：", answer)