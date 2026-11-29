FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir flask requests psycopg2-binary

COPY app.py legacy_service.py ./

RUN useradd -m appuser
USER appuser

# Default command runs app-server; docker-compose overrides this to
# "python3 legacy_service.py" for the legacy-service container.
EXPOSE 5000 6000
CMD ["python3", "app.py"]
