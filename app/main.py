from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .core.agent import AIAgent
from dotenv import load_dotenv
import uvicorn
import os

load_dotenv()

app = FastAPI(title="Project Transition Assistant", version="1.0.0")

agent = AIAgent()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        response = agent.run(request.message)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Project Transition Assistant API"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)