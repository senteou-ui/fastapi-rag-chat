from langchain_core.documents import Document


document = Document(
    page_content="RAG 会先检索知识库中的相关内容，再让大模型基于资料回答。",
    #metadata = 这页书的书名、页码、分类标签
    metadata={
        "source": "rag_intro.txt",
        "chunk_index": 1
    }
)

print("文本内容：")
print(document.page_content)

print()
print("元数据：")
print(document.metadata)