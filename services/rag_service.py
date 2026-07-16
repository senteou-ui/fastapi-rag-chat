import pymysql
from fastapi import HTTPException

from database import get_connection
from services.chat_service import get_ai_client


def split_text(text: str, chunk_size: int = 200, overlap: int = 30):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def save_document_chunks(filename: str, text: str):
    chunks = split_text(text)
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                INSERT INTO documents (title, content)
                VALUES (%s, %s)
            """

            data = [
                (f"{filename} - 第 {index} 段", chunk)
                for index, chunk in enumerate(chunks, start=1)
            ]

            cursor.executemany(sql, data)

        connection.commit()
        return chunks

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"保存文档失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()


def search_document_chunks(keyword: str):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            sql = """
                SELECT id, title, content, created_at
                FROM documents
                WHERE title LIKE %s
                   OR content LIKE %s
                ORDER BY id DESC
                LIMIT 3
            """

            like_keyword = f"%{keyword}%"
            cursor.execute(sql, (like_keyword, like_keyword))
            documents = cursor.fetchall()

        return documents

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"检索知识库失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()


def generate_rag_answer(question: str, documents: list[dict]):
    context = "\n\n".join(
        f"资料标题：{document['title']}\n资料内容：{document['content']}"
        for document in documents
    )

    if not context:
        context = "知识库中没有检索到相关资料。"

    instructions = f"""
你是一个知识库问答助手。
请优先根据下面的知识库资料回答问题。
如果资料中没有答案，请明确说“知识库中没有相关信息”，不要编造。

知识库资料：
{context}
"""

    try:
        client = get_ai_client()

        response = client.responses.create(
            model=__import__("os").getenv("CUSTOM_MODEL"),
            instructions=instructions,
            input=question,
            store=False
        )

        return response.output_text

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"调用大模型失败：{error}"
        ) from error