import pymysql
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from database import get_connection
from schemas import (
    ChatRequest,
    LearningAssistantRequest,
    RAGChatRequest,
    RAGSearchRequest,
)
from services.chat_service import (
    generate_answer,
    get_chat_history,
    get_recent_chat_history,
    save_message,
)
from services.learning_service import (
    get_learning_summary,
    run_real_learning_agent,
)
from services.rag_service import (
    generate_rag_answer,
    save_document_chunks,
    search_document_chunks,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "FastAPI is running"}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {
        "user_id": user_id,
        "message": "用户信息查询成功"
    }


@app.get("/search")
def search(keyword: str):
    return {
        "keyword": keyword,
        "message": "搜索成功"
    }


@app.get("/db-test")
def db_test():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE() AS database_name")
            result = cursor.fetchone()

        return {
            "message": "MySQL 连接成功",
            "database": result["database_name"] if result else None
        }

    except pymysql.MySQLError as error:
        raise HTTPException(
            status_code=500,
            detail=f"数据库连接失败：{error}"
        ) from error

    finally:
        if connection:
            connection.close()


@app.post("/chat")
def chat(request: ChatRequest):
    answer = generate_answer(request.question)

    save_message(request.user_id, "user", request.question)
    save_message(request.user_id, "assistant", answer)

    return {
        "user_id": request.user_id,
        "question": request.question,
        "answer": answer
    }


@app.get("/chat/{user_id}")
def chat_history(user_id: int):
    messages = get_chat_history(user_id)

    return {
        "user_id": user_id,
        "messages": messages
    }


@app.post("/upload-text")
async def upload_text(file: UploadFile = File(...)):
    if not file.filename.endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="目前只支持 .txt 文件"
        )

    content = await file.read()
    text = content.decode("utf-8").strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="上传的文件内容为空"
        )

    chunks = save_document_chunks(file.filename, text)

    return {
        "message": "文档已切分并保存到 MySQL",
        "filename": file.filename,
        "chunk_count": len(chunks),
        "first_chunk_preview": chunks[0][:200]
    }


@app.post("/rag-search")
def rag_search(request: RAGSearchRequest):
    documents = search_document_chunks(request.keyword)

    return {
        "keyword": request.keyword,
        "count": len(documents),
        "documents": documents
    }


@app.post("/rag-chat")
def rag_chat(request: RAGChatRequest):
    documents = search_document_chunks(request.keyword)
    answer = generate_rag_answer(request.question, documents)

    save_message(request.user_id, "user", request.question)
    save_message(request.user_id, "assistant", answer)

    return {
        "user_id": request.user_id,
        "question": request.question,
        "keyword": request.keyword,
        "retrieved_documents": documents,
        "answer": answer
    }


@app.get("/learning-summary/{user_id}")
def learning_summary(user_id: int):
    return get_learning_summary(user_id)


@app.post("/learning-assistant")
def learning_assistant(request: LearningAssistantRequest):
    result = run_real_learning_agent(
        user_id=request.user_id,
        question=request.question
    )

    save_message(request.user_id, "user", request.question)
    save_message(request.user_id, "assistant", result["answer"])

    return result


@app.get("/chat/{user_id}/recent")
def recent_chat_history(user_id: int):
    return {
        "user_id": user_id,
        "messages": get_recent_chat_history(user_id)
    }