FROM python:3.12-alpine AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine AS runtime

WORKDIR /app
RUN apk add --no-cache wget

ENV SERVICE_NAME=agentic-service PORT=8004
COPY --from=builder /install /usr/local
COPY main.py config.py database.py grounding.py grpc_client.py llm.py schemas.py ./
EXPOSE 8004

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8004"]
