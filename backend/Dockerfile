FROM python:3.12-slim

WORKDIR /app

# Копируем приложение
COPY app/ /app
COPY requirements.txt /app/

# Устанавливаем зависимости из файла
RUN pip install --no-cache-dir -r requirements.txt

# Команда для запуска
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
