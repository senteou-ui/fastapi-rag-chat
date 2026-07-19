from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
# langchain_load_split_demo.py 加载和分块

loader = TextLoader(
    "rag_intro.txt",
    encoding="utf-8"
)

documents = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=50,
    chunk_overlap=10
)

chunks = splitter.split_documents(documents)

for index, chunk in enumerate(chunks, start=1):
    print(f"第 {index} 个 Chunk：")
    print("来源：", chunk.metadata["source"])
    print("内容：", chunk.page_content)
    print("-" * 30)