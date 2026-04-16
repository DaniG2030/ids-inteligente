FROM python:3.10-slim

WORKDIR /app

# 🔥 Instalar cliente Firebird
RUN apt update && apt install -y \
    firebird-dev \
    libfbclient2 \
    && rm -rf /var/lib/apt/lists/*

# 🔥 Variable necesaria para fdb
ENV LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu

# 📦 Dependencias
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt \
    && pip install gunicorn

# 📁 Código
COPY . .

# 🔓 Puerto interno
EXPOSE 5000

# 🚀 PRODUCCIÓN (Gunicorn)
CMD ["gunicorn", "--workers=3", "--threads=2", "--timeout=60", "-b", "0.0.0.0:5000", "app:app"]
