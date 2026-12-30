FROM python:3.12-slim
WORKDIR /service
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 api && mkdir data && chown api data
COPY app ./app
COPY scripts ./scripts
COPY alembic.ini .
COPY migrations ./migrations
USER api
EXPOSE 8000
CMD ["sh","-c","exec python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
