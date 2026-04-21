FROM python:3.11-slim

WORKDIR /app

# System deps for AIF360 (needs BLAS) and ReportLab
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc libgomp1 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY demo_data ./demo_data

ENV PORT=8080
EXPOSE 8080

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
