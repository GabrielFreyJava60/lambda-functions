# Lambda Calculator System

## 📁 Структура проекта

```
.
├── lambda_api.py          # Lambda Publisher (HTTP API Handler)
├── calculator.py          # Lambda Subscriber (SNS Handler)
├── LAMBDA_DEPLOYMENT.md   # Подробная инструкция по развертыванию
└── test_cases.json        # Тестовые сценарии для Postman
```

## 🎯 Архитектура

```
Postman/Client
      ↓ HTTP POST/GET
API Gateway HTTP API
      ↓
Lambda Publisher (lambda_api.py)
      ↓ SNS Publish
SNS Topic (CalculatorTopic)
      ↓ Trigger
Lambda Subscriber (calculator.py)
      ↓ Result
CloudWatch Logs
```

## 🔑 Ключевые компоненты

### 1. Lambda Publisher (`lambda_api.py`)

**Цель:** Обработка HTTP запросов и публикация в SNS

**Методы:**
- `GET /` → Health check: `{"status": "up"}`
- `POST /` → Валидация + публикация в SNS

**Валидация:**
- `op1`: должен быть числом (float)
- `op2`: должен быть числом (float)
- `operation`: должен быть строкой (string)

**Статус-коды:**
- `200` - Успех
- `400` - Ошибка валидации
- `500` - Ошибка SNS публикации

**Переменные окружения:**
- `SNS_TOPIC_ARN` - ARN SNS Topic (обязательно!)

### 2. Lambda Subscriber (`calculator.py`)

**Цель:** Выполнение вычислений из SNS сообщений

**Операции:**
- `+` - Сложение
- `-` - Вычитание
- `*` - Умножение
- `/` - Деление

**Вывод:** Результат печатается в CloudWatch через `print()`

**Исключения:**
- `ValueError` - неизвестная операция
- `ZeroDivisionError` - деление на ноль

## 🔐 IAM Policy

Добавьте в роль Lambda Publisher:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "sns:Publish",
            "Resource": "<ARN_вашего_SNS_Topic>"
        }
    ]
}
```

## 🧪 Быстрый тест

### 1. Health Check
```bash
curl -X GET https://YOUR_API_URL/
```

### 2. Вычисление
```bash
curl -X POST https://YOUR_API_URL/ \
  -H "Content-Type: application/json" \
  -d '{
    "op1": 10,
    "op2": 5,
    "operation": "+"
  }'
```

### 3. Проверка результата
```bash
aws logs tail /aws/lambda/CalculatorSubscriber --follow
```

## ✅ Multi-Agent Check Results

### 🏗 Архитектор
- ✅ Lambda Proxy Integration формат соблюден
- ✅ `statusCode`, `headers`, `body` как JSON-строка
- ✅ Корректная структура ответов

### 🧪 QA-Инженер
- ✅ Валидация типов: конвертация в float с обработкой ошибок
- ✅ Обработка некорректных типов → 400
- ✅ Все edge cases покрыты (пустые поля, неверные типы, некорректный JSON)

### 🛠 DevOps
- ✅ Корректное извлечение: `event['Records'][i]['Sns']['Message']`
- ✅ Использование `SNS_TOPIC_ARN` из env
- ✅ IAM Policy документирована
- ✅ Логирование на DEBUG уровне

## 📚 Дополнительные материалы

- **Полная инструкция:** См. `LAMBDA_DEPLOYMENT.md`
- **Тестовые сценарии:** См. `test_cases.json`

## 🚨 Важные замечания

1. **Не используется pydantic** - только стандартные библиотеки
2. **Ручная валидация** - проверка типов через `float()` и `isinstance()`
3. **Логирование DEBUG** - для всех операций
4. **Print в Subscriber** - обязательно для CloudWatch
5. **ValueError** - пробрасывается для неизвестных операций
