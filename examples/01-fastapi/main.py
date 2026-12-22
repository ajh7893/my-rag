from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="My RAG API")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(body: Question):
    return {"question": body.question, "length": len(body.question)}
