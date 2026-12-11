import sys

sys.path.append("source")

from fastapi import FastAPI
from pydantic import BaseModel, Field

from rag_langfuse import ask  # type: ignore

app = FastAPI(title="Multimodal RAG - Team3")


class Question(BaseModel):
    question: str = Field(min_length=3)
    use_web: bool = True


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask_endpoint(body: Question):
    return ask(body.question, use_web=body.use_web)