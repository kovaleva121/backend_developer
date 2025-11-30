# Mini CRM Distribution System

Система распределения лидов между операторами по источникам.

## Запуск проекта

```bash
# Установка зависимостей
pip install fastapi uvicorn sqlalchemy

# Запуск сервера
uvicorn main:app --reload --host 0.0.0.0 --port 8000