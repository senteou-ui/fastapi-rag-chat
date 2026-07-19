from langchain_core.tools import tool

from database import get_connection


@tool
def count_chat_messages(user_id: int) -> str:
    """
    查询指定用户的聊天记录数量。
    这个工具只能读取数量，不能修改或删除聊天记录。
    """
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                SELECT COUNT(*) AS message_count
                FROM chat_messages
                WHERE user_id = %s
            """
            cursor.execute(sql, (user_id,))
            result = cursor.fetchone()

        count = result["message_count"] if result else 0
        return f"用户 {user_id} 有 {count} 条聊天记录。"

    finally:
        if connection:
            connection.close()


result = count_chat_messages.invoke({"user_id": 1})

print(result)