FROM python:3.11-slim
WORKDIR /app
ENV PYTHONPATH=/app:/app/common:/app/model-serving:/app/api
COPY producer-service/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY common ./common
COPY models ./models
COPY producer-service .
CMD ["uvicorn", "producer:app", "--host", "0.0.0.0", "--port", "8001"]
