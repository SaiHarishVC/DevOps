import os
import time
import logging

import pika

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "orderuser")
RABBITMQ_PASSWORD = os.environ["RABBITMQ_PASSWORD"]
QUEUE_NAME = os.getenv("QUEUE_NAME", "orders")
PROCESSING_SECONDS = float(os.getenv("PROCESSING_SECONDS", "3"))


def connect_with_retry():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=60,
        blocked_connection_timeout=30,
        connection_attempts=3,
        retry_delay=2,
    )

    while True:
        try:
            connection = pika.BlockingConnection(parameters)
            logger.info("Connected to RabbitMQ at %s:%s", RABBITMQ_HOST, RABBITMQ_PORT)
            return connection
        except pika.exceptions.AMQPConnectionError:
            logger.exception("RabbitMQ is unavailable; retrying in 5 seconds")
            time.sleep(5)


def main():
    while True:
        connection = connect_with_retry()
        try:
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)

            def callback(ch, method, properties, body):
                message = body.decode("utf-8", errors="replace")
                logger.info("Processing order: %s", message)
                time.sleep(PROCESSING_SECONDS)
                logger.info("Completed order: %s", message)
                ch.basic_ack(delivery_tag=method.delivery_tag)

            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback,
                auto_ack=False,
            )
            logger.info("Consumer started; waiting on queue '%s'", QUEUE_NAME)
            channel.start_consuming()
        except (pika.exceptions.AMQPConnectionError, pika.exceptions.StreamLostError):
            logger.exception("RabbitMQ connection lost; reconnecting")
            time.sleep(5)
        finally:
            if connection.is_open:
                connection.close()


if __name__ == "__main__":
    main()
