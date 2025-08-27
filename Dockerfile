# ===== stage 1: deps =====
FROM python:3.13.6-slim AS builder
WORKDIR /app
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --upgrade pip \
 && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ===== stage 2: runtime =====
FROM python:3.13.6-slim
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Europe/Kyiv
RUN useradd -m app
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY . .
USER app

CMD ["python", "bot.py"]
