from langchain_core.prompts import ChatPromptTemplate


chat_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
你是一个知识库问答助手。
请优先根据下面的资料回答问题。
资料没有答案时，请明确说明不知道。

知识库资料：
{context}
"""
    ),
    (
        "human",
        "{question}"
    )
])

messages = chat_prompt.format_messages(
    context="RAG 是检索增强生成，会先检索知识库，再生成回答。",
    question="RAG 是什么？"
)

for message in messages:
    print(f"{message.type}: {message.content}")
    print()