FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

ENV DB_PATH=/app/data/vestige.db \
    MEDIA_DIR=/app/data/media

# The data dir must be created and chowned before VOLUME: changes made to a
# volume path after it is declared are discarded, leaving it owned by root.
RUN useradd --create-home --uid 1000 vestige \
    && mkdir -p /app/data/media \
    && chown -R vestige:vestige /app
USER vestige

# Snapshots and cached media live here; mount a volume to keep them.
VOLUME ["/app/data"]

CMD ["python", "-m", "vestige"]
