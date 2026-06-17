FROM python:3.11-slim
WORKDIR /app
ENV PYTHONPATH=/app
COPY consumer-service/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY consumer-service .
CMD ["python", "consumer.py"]
