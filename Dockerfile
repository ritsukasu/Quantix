FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl unzip ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
RUN QUANTIX_ALLOW_SQLITE=1 REFLEX_API_URL=https://quantixapihost.invalid reflex export --frontend-only --no-zip && rm -f quantix.db quantix.db-journal
CMD ["python", "serve.py"]
