FROM python:3.11-slim

WORKDIR /app

# Install system deps (needed for audio libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Expose port (Railway overrides via $PORT env var)
EXPOSE 8080

CMD ["python", "server.py"]
