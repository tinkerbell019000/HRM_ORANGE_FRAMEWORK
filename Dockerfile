FROM mcr.microsoft.com/playwright/python:v1.51.0-noble

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3-venv \
    && rm -rf /var/lib/apt/lists/* \
    && python -m venv --system-site-packages "$VIRTUAL_ENV"

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --require-virtualenv -r requirements.txt

COPY . .

RUN mkdir -p /app/reports && chmod -R 777 /app

CMD ["pytest"]
 