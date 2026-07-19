from langchain_core.prompts import PromptTemplate


prompt_template = PromptTemplate.from_template(
    """
你是一个知识库问答助手。
请优先根据知识库资料回答问题。
如果资料中没有答案，请明确说“知识库中没有相关信息”。

知识库资料：
{context}

用户问题：
{question}
"""
)

context = "RAG 是 Retrieval-Augmented Generation，中文叫检索增强生成。"
question = "RAG 是什么？"

prompt = prompt_template.format(
    context=context,
    question=question
)

print(prompt)