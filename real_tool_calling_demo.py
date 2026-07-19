import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from services.learning_service import get_learning_summary
from services.rag_service import search_document_chunks


load_dotenv(Path(__file__).with_name(".env"), override=True)


client = OpenAI(
    api_key=os.getenv("CUSTOM_API_KEY"),
    base_url=os.getenv("CUSTOM_BASE_URL")
)


tools = [
    {
        "type": "function",
        "name": "get_learning_summary",
        "description": "查询用户的学习记录统计，包括总消息数、用户提问数和 AI 回复数。",
        "parameters": {
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "integer",
                    "description": "用户 ID"
                }
            },
            "required": ["user_id"],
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
                    "description": "用于检索知识库的核心关键词，例如 RAG、MySQL、FastAPI"
                }
            },
            "required": ["keyword"],
            "additionalProperties": False
        }
    }
]


def execute_tool(tool_name: str, arguments: dict):
    """只允许执行我们注册过的两个工具。"""

    if tool_name == "get_learning_summary":
        return get_learning_summary(arguments["user_id"])

    if tool_name == "search_knowledge_base":
        return search_document_chunks(arguments["keyword"])

    return {"error": f"不允许调用工具：{tool_name}"}


question = "用户 1 一共有多少聊天记录？"

input_items = [
    {
        "role": "user",
        "content": question
    }
]

response = client.responses.create(
    model=os.getenv("CUSTOM_MODEL"),
    instructions=(
        "你是 AI 学习助手。"
        "需要学习记录时调用 get_learning_summary。"
        "需要解释 RAG、MySQL 或 FastAPI 等知识时调用 search_knowledge_base。"
        "只能根据工具返回的知识回答，不要编造。"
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
    print("模型没有调用工具，直接回答：")
    print(response.output_text)

else:
    input_items.extend(response.output)

    for tool_call in function_calls:
        arguments = json.loads(tool_call.arguments)

        print("模型决定调用工具：", tool_call.name)
        print("模型传入参数：", arguments)

        tool_result = execute_tool(tool_call.name, arguments)

        print("工具执行结果：", tool_result)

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

    final_response = client.responses.create(
        model=os.getenv("CUSTOM_MODEL"),
        instructions="根据工具结果，用简洁中文回答用户问题。",
        input=input_items,
        tools=tools,
        store=False
    )

    print("\n最终回答：")
    print(final_response.output_text)