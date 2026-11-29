FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN addgroup --system appuser && adduser --system --ingroup appuser appuser

COPY --chown=appuser:appuser src /app

USER appuser

EXPOSE 8000

CMD ["sh", "-c", "python -m app.db.manage && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
