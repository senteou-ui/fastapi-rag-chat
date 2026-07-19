from pydantic import BaseModel


class ChatRequest(BaseModel):
    user_id: int
    question: str


class RAGSearchRequest(BaseModel):
    keyword: str


class RAGChatRequest(BaseModel):
    user_id: int
    question: str
    keyword: str

class LearningAssistantRequest(BaseModel):
    user_id: int
    question: str
    keyword: str = ""