FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt /app/

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    poppler-utils \
    libpoppler-cpp-dev \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

COPY . /app

RUN mkdir -p /vol/web/static /vol/web/media

ENV DJANGO_SETTINGS_MODULE=mazan_legal.settings

EXPOSE 8000

CMD ["gunicorn", "mazan_legal.wsgi:application", "--bind", "0.0.0.0:8000"]
