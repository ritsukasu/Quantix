FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl unzip ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
RUN QUANTIX_ALLOW_SQLITE=1 REFLEX_API_URL=https://quantixapihost.invalid reflex export --frontend-only --no-zip && rm -f quantix.db quantix.db-journal
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 CMD curl -fsS http://localhost:${PORT:-10000}/healthz || exit 1
CMD ["python", "serve.py"]
