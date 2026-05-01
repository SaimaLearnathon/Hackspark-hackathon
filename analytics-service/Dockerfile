FROM python:3.12-alpine AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine AS runtime

WORKDIR /app
RUN apk add --no-cache wget

ENV SERVICE_NAME=analytics-service PORT=8003
COPY --from=builder /install /usr/local
COPY main.py central_api.py config.py dates.py grpc_server.py ./
EXPOSE 8003

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]
