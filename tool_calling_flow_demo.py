from services.learning_service import get_learning_summary
from services.rag_service import search_document_chunks


tools = [
    {
        "name": "get_learning_summary",
        "description": "查询用户的聊天和学习记录统计。",
        "parameters": {
            "user_id": "整数，用户 ID"
        }
    },
    {
        "name": "search_knowledge_base",
        "description": "从知识库中检索与关键词相关的文档。",
        "parameters": {
            "keyword": "字符串，检索关键词"
        }
    }
]


def fake_model_choose_tool(question: str):
    """模拟大模型根据问题返回工具调用指令。"""

    summary_words = ["多少", "统计", "消息", "记录"]

    if any(word in question for word in summary_words):
        return {
            "tool_name": "get_learning_summary",
            "arguments": {
                "user_id": 1
            }
        }

    return {
        "tool_name": "search_knowledge_base",
        "arguments": {
            "keyword": "RAG"
        }
    }


def execute_tool(tool_call: dict):
    """根据模型给出的工具名，执行对应 Python 函数。"""

    tool_name = tool_call["tool_name"]
    arguments = tool_call["arguments"]

    if tool_name == "get_learning_summary":
        return get_learning_summary(arguments["user_id"])

    if tool_name == "search_knowledge_base":
        return search_document_chunks(arguments["keyword"])

    return {"error": "没有找到对应工具"}


question = "我一共有多少聊天记录？"

print("用户问题：", question)

tool_call = fake_model_choose_tool(question)
print("\n模型决定调用：", tool_call)

tool_result = execute_tool(tool_call)
print("\n工具执行结果：", tool_result)