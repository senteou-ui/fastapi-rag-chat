import os

import pymysql
from fastapi import HTTPException
from openai import OpenAI

from database import get_connection


def get_ai_client():
    return OpenAI(
        api_key=os.getenv("CUSTOM_API_KEY"),
        base_url=os.getenv("CUSTOM_BASE_URL")
    )


def generate_answer(question: str):
    try:
        client = get_ai_client()

        response = client.responses.create(
            model=os.getenv("CUSTOM_MODEL"),
            instructions="你是一个乐于帮助用户的 AI 助手。",
            input=question,
            store=False
        )

        return response.output_text

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"调用大模型失败：{error}"
        ) from error


def save_message(user_id: int, role: str, content: str):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                INSERT INTO chat_messages (user_id, role, content)
                VALUES (%s, %s, %s)
            """
            cursor.execute(sql, (user_id, role, content))

        connection.commit()

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"保存聊天记录失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()


def get_chat_history(user_id: int):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                SELECT role, content, created_at
                FROM chat_messages
                WHERE user_id = %s
                ORDER BY created_at ASC
            """
            cursor.execute(sql, (user_id,))
            messages = cursor.fetchall()

        return messages

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"查询聊天记录失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()

def get_recent_chat_history(user_id: int, limit: int = 6):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                SELECT role, content, created_at
                FROM chat_messages
                WHERE user_id = %s
                ORDER BY id DESC
                LIMIT %s
            """

            cursor.execute(sql, (user_id, limit))
            messages = cursor.fetchall()

        return list(reversed(messages))

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"查询最近聊天记录失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()