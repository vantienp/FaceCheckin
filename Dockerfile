# Stage 1: Runtime
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app"

# Set the working directory in the container
WORKDIR /app

# Install only necessary system dependencies (libglib2.0-0 for some image processing internals)
# We don't need libgl1-mesa-glx since we're using opencv-python-headless
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies separately to leverage Docker caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Create a non-root user with specific UID/GID for security
RUN groupadd -r appgroup && useradd -r -g appgroup -u 1001 appuser && \
    mkdir -p data logs models && \
    chown -R appuser:appgroup /app

# Copy the application code and models last (frequently changed layers)
COPY --chown=appuser:appgroup models/ ./models/
COPY --chown=appuser:appgroup app/ ./app/
COPY --chown=appuser:appgroup run_app.py .

# Switch to the non-root user
USER appuser

# Expose the port the app runs on
EXPOSE 8000

# Healthcheck using python3
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import http.client; conn = http.client.HTTPConnection('localhost', 8000); conn.request('GET', '/health'); r = conn.getresponse(); exit(0 if r.status == 200 else 1)" || exit 1

# Start the application with optimized uvicorn settings
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
