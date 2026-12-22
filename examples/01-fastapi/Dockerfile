FROM python:3.12-alpine
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY main.py .
CMD ["python", "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8080"]
