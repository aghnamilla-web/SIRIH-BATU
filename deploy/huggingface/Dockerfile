# SIRIH-BATU API on Hugging Face Spaces (Docker SDK, free CPU, no card needed).
# This file and README.md are the whole Space: the build downloads backend/ and data/processed/
# from the GitHub repo. After pushing to GitHub, use Space Settings > "Factory rebuild" to update.
FROM python:3.11-slim

ARG REPO=aghnamilla-web/SIRIH-BATU
ARG BRANCH=main

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DATA_DIR=/srv/data/processed \
    TILE_CACHE_SIZE=1024 \
    CORS_ORIGIN_REGEX=https://.*\\.vercel\\.app \
    CORS_ORIGINS=http://localhost:5173

# Download the repo snapshot and keep only what the API needs (rasterio wheels bundle GDAL).
RUN python -c "import io, tarfile, urllib.request; \
url = 'https://codeload.github.com/${REPO}/tar.gz/refs/heads/${BRANCH}'; \
tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url).read()), mode='r:gz').extractall('/tmp/src')" \
 && mkdir -p /srv/data \
 && mv /tmp/src/*/backend /srv/backend \
 && mv /tmp/src/*/data/processed /srv/data/processed \
 && rm -rf /tmp/src \
 && pip install /srv/backend \
 && useradd --uid 1000 --create-home user

WORKDIR /srv/backend
USER user
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860", "--workers", "1", "--no-access-log", "--proxy-headers", "--forwarded-allow-ips=*"]
