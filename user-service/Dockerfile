FROM python:3.12-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends wget && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir bcrypt fastapi psycopg[binary] PyJWT uvicorn

ENV SERVICE_NAME=user-service PORT=8001
COPY main.py config.py database.py schemas.py security.py ./
COPY routers ./routers
EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
