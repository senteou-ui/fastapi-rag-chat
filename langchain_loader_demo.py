from langchain_community.document_loaders import TextLoader


loader = TextLoader(
    "rag_intro.txt",
    encoding="utf-8"
)

documents = loader.load()

for document in documents:
    print("文本内容：")
    print(document.page_content)

    print()
    print("元数据：")
    print(document.metadata)