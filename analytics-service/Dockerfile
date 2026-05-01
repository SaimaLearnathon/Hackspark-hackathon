FROM python:3.12-slim AS builder

RUN pip install --no-cache-dir --prefix=/install fastapi uvicorn

FROM python:3.12-slim AS runtime

WORKDIR /app
RUN apt-get update \
  && apt-get install -y --no-install-recommends wget \
  && rm -rf /var/lib/apt/lists/*

ENV SERVICE_NAME=analytics-service PORT=8003
COPY --from=builder /install /usr/local
COPY main.py .
EXPOSE 8003

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]
