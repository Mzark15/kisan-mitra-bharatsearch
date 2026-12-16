FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ backend/
COPY frontend/ frontend/
COPY data/ data/
COPY indexes/ indexes/
COPY indexes_multilingual/ indexes_multilingual/
COPY indexes_symptoms/ indexes_symptoms/
COPY evaluation/*.json evaluation/

RUN useradd --create-home appuser

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http' + chr(58) + chr(47)*2 + '127.0.0.1:' + os.environ.get('PORT', '8000') + '/api/v1/health', timeout=4)"

CMD ["sh", "-c", "python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
