FROM python:3.11-slim

WORKDIR /app

# Install system dependencies needed for scientific packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create runtime directories (instance for SQLite, reports for PDFs, ml for joblib)
RUN mkdir -p instance reports app/ml

# HuggingFace Spaces requires port 7860
EXPOSE 7860

# HuggingFace Spaces runs as UID 1000 by default. Set up permissions.
RUN useradd -m -u 1000 user && chown -R user:user /app
USER user

# Start with Gunicorn on port 7860
# --timeout 120 gives the ML auto-trainer time to finish on first boot
CMD ["gunicorn", "run:app", "--bind", "0.0.0.0:7860", "--workers", "2", "--timeout", "120"]
