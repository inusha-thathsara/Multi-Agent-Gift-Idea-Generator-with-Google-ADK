FROM python:3.12-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080 \
    DEFAULT_MODEL=gemini-3.1-flash-lite \
    GOOGLE_GENAI_USE_VERTEXAI=false

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY gift_advisor/ ./gift_advisor/
COPY static/ ./static/
COPY web_app.py .

# Expose default Cloud Run port
EXPOSE 8080

# Run FastAPI app with uvicorn
CMD exec uvicorn web_app:app --host 0.0.0.0 --port ${PORT:-8080}
