import logging
import os
import sys
import time

import pika


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
USER = os.getenv("RABBITMQ_USER", "orderuser")
PASSWORD = os.environ["RABBITMQ_PASSWORD"]
QUEUE = os.getenv("QUEUE_NAME", "orders")


def main() -> None:
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    if count < 1:
        raise SystemExit("Message count must be at least 1")

    credentials = pika.PlainCredentials(USER, PASSWORD)
    parameters = pika.ConnectionParameters(
        host=HOST,
        port=PORT,
        credentials=credentials,
        heartbeat=60,
        connection_attempts=10,
        retry_delay=3,
    )

    connection = pika.BlockingConnection(parameters)
    try:
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE, durable=True)
        # Ask RabbitMQ to confirm each publish so the Job does not report
        # success before the broker has acknowledged the messages.
        channel.confirm_delivery()

        for number in range(1, count + 1):
            message = f"Order-{number}"
            channel.basic_publish(
                exchange="",
                routing_key=QUEUE,
                body=message.encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=2),
                mandatory=True,
            )
            logger.info("Published %s", message)

        logger.info("Published %s messages to queue '%s'", count, QUEUE)
    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()
