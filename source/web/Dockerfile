FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir flask requests

COPY app.py .

# Runs as non-root for defense-in-depth (least privilege principle applied
# even at the container level, not just the network level).
RUN useradd -m appuser
USER appuser

EXPOSE 80
CMD ["python3", "app.py"]
