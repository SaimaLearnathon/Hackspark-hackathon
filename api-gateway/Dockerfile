FROM python:3.12-alpine AS builder

RUN pip install --no-cache-dir --prefix=/install fastapi httpx uvicorn

FROM python:3.12-alpine AS runtime

WORKDIR /app
RUN apk add --no-cache wget

ENV SERVICE_NAME=api-gateway PORT=8000
COPY --from=builder /install /usr/local
COPY main.py .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
