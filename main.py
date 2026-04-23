import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Literal

app = FastAPI(title="SMS Spam Detection Service", version="1.0.0")

OLLAMA_URL = "http://localhost:11435/api/generate"
MODEL_NAME = "qwen2.5:0.5b"

class SMSRequest(BaseModel):
    """Модель запроса для классификации SMS.

    Attributes:
        message (str): Текст SMS-сообщения, который необходимо классифицировать.
    """
    message: str


class SMSResponse(BaseModel):
    """Модель ответа с результатом классификации.

    Attributes:
        category (Literal["spam", "ham"]): Категория сообщения ('spam' или 'ham').
        explanation (str): Пояснение или сырой ответ модели.
        model_used (str): Имя модели, использованной для классификации.
    """
    category: Literal["spam", "ham"]
    explanation: str
    model_used: str


def call_ollama(prompt: str) -> str:
    """Отправляет запрос в Ollama API для генерации ответа.

    Args:
        prompt (str): Промпт (запрос), отправляемый модели.

    Returns:
        str: Текст ответа, сгенерированный моделью.

    Raises:
        HTTPException: Если при обращении к Ollama произошла ошибка сети или сервис недоступен.
    """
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
    """Эндпоинт для классификации входящего SMS-сообщения.

    Формирует промпт с системными инструкциями, отправляет его в модель,
    анализирует ответ и возвращает структурированный результат.

    Args:
        request (SMSRequest): Объект, содержащий текст сообщения.

    Returns:
        SMSResponse: Объект с категорией (spam/ham), пояснением и именем модели.
    """
    system_instruction = (
        "You are a spam classification expert."
        "Classify the SMS message as either 'spam' or 'ham'."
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
    """Корневой эндпоинт для проверки состояния сервиса.

    Returns:
        dict: Словарь со статусом работы сервиса и его названием.
    """
    return {"status": "running", "service": "SMS Spam Detector"}