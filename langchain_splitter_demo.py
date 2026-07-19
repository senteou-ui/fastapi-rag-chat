from langchain_text_splitters import RecursiveCharacterTextSplitter


text = """
RAG 是 Retrieval-Augmented Generation，中文是检索增强生成。
它会先从知识库中检索和用户问题相关的资料，再把资料和问题一起交给大模型生成回答。

FastAPI 可以用来开发 AI 应用后端接口。
MySQL 可以保存用户信息、聊天记录和文档内容。
"""

splitter = RecursiveCharacterTextSplitter(
    chunk_size=50,
    chunk_overlap=10
)

documents = splitter.create_documents([text])

for index, document in enumerate(documents, start=1):
    print(f"第 {index} 个 Chunk：")
    print(document.page_content)
    print("-" * 30)