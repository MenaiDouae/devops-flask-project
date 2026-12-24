FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.11-slim

WORKDIR /app

# Remove build tools not needed at runtime
RUN python -m pip uninstall -y setuptools wheel

# Create a non-root user
RUN useradd --create-home appuser

COPY --from=builder /install /usr/local

COPY app.py .

# Run as non-root user
USER appuser

EXPOSE 5000

# Check application health
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health')"

CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
