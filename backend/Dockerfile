FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8000 \
    EPHEMERIS_PATH=/data/de440s.bsp \
    CORS_ORIGINS='["https://localhost"]'

WORKDIR /app

# Bake the pinned DE440s kernel into the image; no persistent disk is needed.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /data \
    && curl --fail --location --retry 3 --output /data/de440s.bsp \
       https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp \
    && python -c "import hashlib,pathlib; p=pathlib.Path('/data/de440s.bsp'); actual=hashlib.sha256(p.read_bytes()).hexdigest(); expected='c1c7feab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2'; print('DE440s SHA-256:', actual); assert actual == expected, 'DE440s checksum mismatch'" \

COPY requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
