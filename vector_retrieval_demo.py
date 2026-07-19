from math import sqrt


KEYWORDS = ["rag", "检索", "增强", "生成", "mysql", "数据库", "sql"]


def demo_embedding(text: str):
    normalized_text = text.lower()

    return [
        normalized_text.count(keyword)
        for keyword in KEYWORDS
    ]


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))
    length_a = sqrt(sum(a * a for a in vector_a))
    length_b = sqrt(sum(b * b for b in vector_b))

    if length_a == 0 or length_b == 0:
        return 0.0

    return dot_product / (length_a * length_b)


documents = [
    {
        "title": "RAG 入门",
        "content": "RAG 是检索增强生成，会先检索知识库，再生成回答。"
    },
    {
        "title": "MySQL 入门",
        "content": "MySQL 是关系型数据库，可以使用 SQL 查询数据。"
    },
    {
        "title": "FastAPI 入门",
        "content": "FastAPI 可以快速开发 Python Web 接口。"
    }
]

question = "检索增强生成是什么？"
question_vector = demo_embedding(question)

results = []

for document in documents:
    document_vector = demo_embedding(document["content"])
    score = cosine_similarity(question_vector, document_vector)

    results.append({
        "title": document["title"],
        "score": score
    })

results.sort(key=lambda item: item["score"], reverse=True)

print("用户问题：", question)
print()

for result in results:
    print(result["title"], "相似度：", round(result["score"], 3))

print()
print("最相关文档：", results[0]["title"])