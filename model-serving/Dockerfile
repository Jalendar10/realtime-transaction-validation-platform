FROM python:3.11-slim
WORKDIR /app
ENV PYTHONPATH=/app:/app/common:/app/model-serving:/app/api
COPY model-serving/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY common ./common
COPY models ./models
COPY model-serving .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8010"]
