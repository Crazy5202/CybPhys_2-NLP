FROM ubuntu:24.04

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    curl \
    zstd

RUN curl -fsSL https://ollama.com/install.sh | sh

WORKDIR /app

RUN pip install --break-system-packages fastapi uvicorn requests pandas

RUN ollama serve & sleep 5 && ollama pull qwen2.5:0.5b

COPY main.py .

EXPOSE 8000 11434

CMD ollama serve & sleep 5 && uvicorn main:app --host 0.0.0.0 --port 8000