FROM python:3.11.8-slim-bookworm

# Устанавливаем системные зависимости, часто нужны для сборки некоторых пайтон-пакетов
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# копируем файл с зависимостями
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY ./app /app

# Устанавливаем рабочую директорию
WORKDIR /app

# Команда для запуска
# Используем порт 80 внутри контейнера
ENTRYPOINT ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "80"]
