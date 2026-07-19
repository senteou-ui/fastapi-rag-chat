import pymysql
from fastapi import HTTPException

from database import get_connection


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