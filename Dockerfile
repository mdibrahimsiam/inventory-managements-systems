FROM python:3.13-slim

# Keep Python from writing .pyc files and buffering stdout inside the container.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies in a separate layer so they stay cached when source code changes.
COPY pyproject.toml ./
COPY app ./app
RUN pip install --no-cache-dir .

COPY . .

EXPOSE 8000

# Run uvicorn directly so the container stops cleanly on SIGTERM.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
