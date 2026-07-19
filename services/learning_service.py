import json
import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from fastapi import HTTPException

from database import get_connection
from services.rag_service import search_document_chunks
from services.chat_service import get_ai_client, get_recent_chat_history

load_dotenv(
    Path(__file__).resolve().parent.parent / ".env",
    override=True
)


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
            "total_messages": int(result["total_messages"] or 0),
            "user_messages": int(result["user_messages"] or 0),
            "assistant_messages": int(result["assistant_messages"] or 0),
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


tools = [
    {
        "type": "function",
        "name": "get_learning_summary",
        "description": "查询当前用户的聊天和学习记录统计。",
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "search_knowledge_base",
        "description": "从知识库中检索与用户问题相关的文档。",
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "用于检索的核心关键词，例如 RAG、MySQL、FastAPI"
                }
            },
            "required": ["keyword"],
            "additionalProperties": False
        }
    }
]


def execute_tool(tool_name: str, arguments: dict, user_id: int):
    """模型只能调用已注册的只读工具。"""

    if tool_name == "get_learning_summary":
        # user_id 来自接口登录用户，不能让模型自行指定其他用户。
        return get_learning_summary(user_id)

    if tool_name == "search_knowledge_base":
        keyword = arguments["keyword"].strip()
        documents = search_document_chunks(keyword)

        if documents:
            return documents

        known_keywords = ["RAG", "MySQL", "FastAPI"]

        for known_keyword in known_keywords:
            if known_keyword.lower() in keyword.lower():
                return search_document_chunks(known_keyword)

        return []

    return {"error": f"不允许调用工具：{tool_name}"}


def run_real_learning_agent(user_id: int, question: str):
    history = get_recent_chat_history(user_id)

    input_items = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in history
    ]

    input_items.append(
        {
            "role": "user",
            "content": question
        }
    )

    tool_names = []

    try:
        client = get_ai_client()

        for _ in range(3):
            response = client.responses.create(
                model=os.getenv("CUSTOM_MODEL"),
                instructions=(
                    "你是 AI 学习助手。"
                    "查询学习记录时调用 get_learning_summary。"
                    "回答 RAG、MySQL、FastAPI 等知识问题时调用 "
                    "search_knowledge_base。"
                    "必须根据工具返回的信息回答，不要编造。"
                ),
                input=input_items,
                tools=tools,
                tool_choice="auto",
                store=False
            )

            function_calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            if not function_calls:
                return {
                    "answer": response.output_text,
                    "tools_used": tool_names
                }

            input_items.extend(response.output)

            for tool_call in function_calls:
                arguments = json.loads(tool_call.arguments)
                tool_names.append(tool_call.name)

                tool_result = execute_tool(
                    tool_name=tool_call.name,
                    arguments=arguments,
                    user_id=user_id
                )

                input_items.append(
                    {
                        "type": "function_call_output",
                        "call_id": tool_call.call_id,
                        "output": json.dumps(
                            tool_result,
                            ensure_ascii=False,
                            default=str
                        )
                    }
                )

        raise HTTPException(
            status_code=500,
            detail="工具调用次数超过限制。"
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"学习助手调用失败：{error}"
        ) from error