from fastapi import FastAPI
from pydantic import BaseModel

#func that processes user question
from llm import answer_question

#create FastAPI application
app = FastAPI(title="Procurement Insight Assistant")

#check whether the application is running
class Question(BaseModel):
    question: str

@app.get("/")
def home():
    return {"status": "running", "usage": "POST /ask with {\"question\": \"...\"}"}

#take user question and return answer
@app.post("/ask")
def ask(body: Question):
    
    #send q to llm.py for processing
    result = answer_question(body.question)
    
    #return answer
    return {
        "question": body.question,
        "answer": result["answer"],
        "rows_used": result["rows_used"],
        "warnings": result["warnings"],
        "filters": result["filters"],
    }