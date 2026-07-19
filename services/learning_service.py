import pymysql
from fastapi import HTTPException

from database import get_connection
from services.rag_service import search_document_chunks

def get_learning_summary(user_id: int):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                SELECT
                    COUNT(*) AS total_messages,
                    SUM(role = 'user') AS user_messages,
                    SUM(role = 'assistant') AS assistant_messages,
                    MAX(created_at) AS last_message_at
                FROM chat_messages
                WHERE user_id = %s
            """

            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()

        return {
            "user_id": user_id,
            "total_messages": result["total_messages"] or 0,
            "user_messages": result["user_messages"] or 0,
            "assistant_messages": result["assistant_messages"] or 0,
            "last_message_at": result["last_message_at"]
        }

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"查询学习数据失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()

def ask_learning_assistant(user_id: int, question: str, keyword: str):
    summary_words = ["多少", "统计", "记录", "消息", "学习情况"]

    if any(word in question for word in summary_words):
        summary = get_learning_summary(user_id)

        return {
            "action": "get_learning_summary",
            "message": "我判断你想查看学习记录统计。",
            "result": summary
        }

    if keyword:
        documents = search_document_chunks(keyword)

        return {
            "action": "search_knowledge_base",
            "message": f"我判断你想查询知识库，检索关键词是：{keyword}",
            "result": documents
        }

    return {
        "action": "need_keyword",
        "message": "这是知识类问题，请同时填写 keyword，例如 RAG。",
        "result": []
    }