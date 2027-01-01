FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN pip install --no-cache-dir pika==1.3.2

COPY consumer.py .
USER 10001

CMD ["python", "consumer.py"]


# docker build -t rabbitmq-consumer:latest .
# kind load docker-image rabbitmq-consumer:latest

# kind load docker-image order-con:latest --name demo