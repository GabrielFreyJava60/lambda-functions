# Как запустить и протестировать проект

## Проблема с Python 3.15

У вас установлен Python 3.15, который пока не поддерживается библиотекой `pydantic-core`.

### Решение 1: Использовать старую версию Python (рекомендуется)

Установите Python 3.11 или 3.12:

```bash
# Через Homebrew (если на macOS)
brew install python@3.12

# Создайте виртуальное окружение
python3.12 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install fastapi uvicorn pydantic requests python-dotenv
```

### Решение 2: Использовать совместимость ABI3

```bash
export PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
pip3 install fastapi uvicorn pydantic requests python-dotenv
```

## Запуск сервера

После установки зависимостей:

```bash
cd /Users/oneofthepixels/Java60/open_ai/open-ai
python3 run_server.py
```

Сервер запустится на `http://localhost:8010`

## Тестирование через Jupyter Notebook

1. Установите Jupyter:
```bash
pip3 install jupyter
```

2. Запустите Jupyter:
```bash
jupyter notebook test_api.ipynb
```

3. В открывшемся браузере выполняйте ячейки последовательно

## Тестирование через curl

### User1 - POST с cityTo:
```bash
curl -X POST "http://localhost:8010/travel/info" \
  -H "X-API-Key: user1-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"countryFrom": "USA", "cityTo": "Paris"}'
```

### User2 - POST с countryTo:
```bash
curl -X POST "http://localhost:8010/travel/info" \
  -H "X-API-Key: user2-api-key-67890" \
  -H "Content-Type: application/json" \
  -d '{"countryFrom": "USA", "countryTo": "France"}'
```

### Admin - Статистика:
```bash
curl "http://localhost:8010/users/statistics" \
  -H "X-API-Key: admin-api-key-admin"
```

### Тест валидации (ошибка):
```bash
curl -X POST "http://localhost:8010/travel/info" \
  -H "X-API-Key: user1-api-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"countryFrom": "USA", "countryTo": "France", "cityTo": "Paris"}'
```

## API Ключи

- **user1**: `user1-api-key-12345` (role: user)
- **user2**: `user2-api-key-67890` (role: user)
- **admin**: `admin-api-key-admin` (role: admin)

## Документация API

После запуска сервера:
- Swagger UI: http://localhost:8010/docs
- ReDoc: http://localhost:8010/redoc



