import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Literal

app = FastAPI(title="SMS Spam Detection Service", version="1.0.0")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:0.5b"

class SMSRequest(BaseModel):
    message: str


class SMSResponse(BaseModel):
    category: Literal["spam", "ham"]
    explanation: str
    model_used: str


def call_ollama(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "temperature": 0.0
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Ollama service error: {e}")


@app.post("/classify", response_model=SMSResponse)
def classify_sms(request: SMSRequest):
    system_instruction = (
        "You are a spam classification expert. "
        "Classify the SMS message as either 'spam' or 'ham'. "
        "Answer with ONLY one word: 'spam' or 'ham'."
    )
    
    full_prompt = f"{system_instruction}\n\nMessage: {request.message}"
    
    raw_response = call_ollama(full_prompt).lower()
    
    category = "ham"
    if "spam" in raw_response:
        category = "spam"
    
    explanation = raw_response if raw_response not in ["spam", "ham"] else f"Classified as {category}"

    return SMSResponse(
        category=category,
        explanation=explanation,
        model_used=MODEL_NAME
    )


@app.get("/")
def read_root():
    return {"status": "running", "service": "SMS Spam Detector"}