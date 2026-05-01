FROM python:3.12-alpine AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine AS runtime

WORKDIR /app
RUN apk add --no-cache wget

ENV SERVICE_NAME=rental-service PORT=8002
COPY --from=builder /install /usr/local
COPY main.py central_api.py config.py ./
COPY routers ./routers
COPY services ./services
COPY utils ./utils
EXPOSE 8002

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
