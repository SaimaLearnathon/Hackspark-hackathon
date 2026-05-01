FROM python:3.12-alpine AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-alpine AS runtime

WORKDIR /app
RUN apk add --no-cache wget

ENV SERVICE_NAME=user-service PORT=8001
COPY --from=builder /install /usr/local
COPY main.py central_api.py config.py database.py schemas.py security.py ./
COPY routers ./routers
EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
