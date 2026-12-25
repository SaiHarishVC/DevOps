##############################################
# Stage 1: run the tests. A failing test stops the build.
##############################################
FROM python:3.13-slim-trixie AS builder

WORKDIR /app
COPY main.py .
COPY game/ game/
COPY tests/ tests/

RUN python -m unittest discover -s tests

##############################################
# Stage 2: distroless image with only the game
##############################################

FROM gcr.io/distroless/python3-debian13:nonroot

WORKDIR /app
COPY --from=builder /app/main.py .
COPY --from=builder /app/game game/
ENV PYTHONDONTWRITEBYTECODE=1 
    PYTHONUNBUFFERED=1 
    HOST=0.0.0.0

EXPOSE 8000

ENTRYPOINT ["/usr/bin/python", "main.py"]
