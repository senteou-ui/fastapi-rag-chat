from math import sqrt


def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    length_a = sqrt(sum(a * a for a in vector_a))
    length_b = sqrt(sum(b * b for b in vector_b))

    return dot_product / (length_a * length_b)


rag_document_vector = [0.9, 0.8, 0.1]
mysql_document_vector = [0.1, 0.2, 0.9]

question_vector = [0.8, 0.7, 0.2]

rag_score = cosine_similarity(question_vector, rag_document_vector)
mysql_score = cosine_similarity(question_vector, mysql_document_vector)

print("问题和 RAG 文档的相似度：", round(rag_score, 3))
print("问题和 MySQL 文档的相似度：", round(mysql_score, 3))