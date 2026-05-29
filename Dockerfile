# Учебный Dockerfile. В secure-версии: distroless-образ, непривилегированный пользователь.
FROM python:3.9-slim

WORKDIR /app

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

EXPOSE 5000

# ПРОБЛЕМА (Checkov CKV_DOCKER_3): контейнер запускается от root.
# В secure-версии добавляется: RUN useradd -m appuser && USER appuser
CMD ["python", "app.py"]
