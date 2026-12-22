FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV COOKIE_SECURE=1 PYTHONUNBUFFERED=1
USER nobody
CMD ["python", "server.py"]
