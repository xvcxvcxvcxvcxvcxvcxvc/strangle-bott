FROM python:3.11-slim-bookworm

# git is used by the Downloader cog, Java by the managed Lavalink server (Audio cog)
RUN apt-get update \
    && apt-get install -y --no-install-recommends git openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .

ENV PYTHONUNBUFFERED=1
CMD ["sh", "/app/docker/start.sh"]
