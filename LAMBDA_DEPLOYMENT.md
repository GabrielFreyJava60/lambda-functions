# AWS Lambda Deployment Guide

## 📋 Описание проекта

Система обработки вычислений через API Gateway и SNS, состоящая из двух Lambda функций:
- **lambda_api.py** - Publisher (обработчик HTTP API)
- **calculator.py** - Subscriber (обработчик SNS сообщений)

## 🚀 Пошаговая инструкция по развертыванию

### Шаг 1: Создание SNS Topic

1. Откройте AWS Console → SNS
2. Создайте Standard Topic с именем `CalculatorTopic`
3. Скопируйте ARN топика (например: `arn:aws:sns:us-east-1:123456789012:CalculatorTopic`)

### Шаг 2: Создание Lambda Subscriber (calculator.py)

1. Откройте AWS Console → Lambda → Create function
2. Параметры:
   - Function name: `CalculatorSubscriber`
   - Runtime: **Python 3.12**
   - Architecture: x86_64
3. Скопируйте код из `calculator.py` в редактор Lambda
4. Deploy
5. Configuration → Triggers → Add trigger:
   - Source: SNS
   - SNS topic: `CalculatorTopic`
   - Enable trigger: ✅

### Шаг 3: Создание Lambda Publisher (lambda_api.py)

1. Откройте AWS Console → Lambda → Create function
2. Параметры:
   - Function name: `CalculatorPublisher`
   - Runtime: **Python 3.12**
   - Architecture: x86_64
3. Скопируйте код из `lambda_api.py` в редактор Lambda
4. Configuration → Environment variables:
   - Key: `SNS_TOPIC_ARN`
   - Value: `<ARN вашего SNS Topic из Шага 1>`
5. Deploy

### Шаг 4: Настройка IAM Policy для Publisher

1. Откройте Lambda → CalculatorPublisher → Configuration → Permissions
2. Кликните на роль (например: `CalculatorPublisher-role-xxxxx`)
3. Add permissions → Create inline policy
4. JSON:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": "sns:Publish",
            "Resource": "arn:aws:sns:us-east-1:123456789012:CalculatorTopic"
        }
    ]
}
```
5. Назовите политику `SNSPublishPolicy` и создайте

### Шаг 5: Создание API Gateway HTTP API

1. AWS Console → API Gateway → Create API
2. Выберите **HTTP API** → Build
3. Integrations:
   - Integration type: Lambda
   - Lambda function: `CalculatorPublisher`
   - API name: `CalculatorAPI`
4. Routes:
   - `GET /`
   - `POST /`
5. Deploy → Stage: `$default`
6. Скопируйте Invoke URL (например: `https://abc123.execute-api.us-east-1.amazonaws.com`)

## 🧪 Тестирование в Postman

### Test 1: Health Check (GET)

**Request:**
```
GET https://abc123.execute-api.us-east-1.amazonaws.com/
```

**Expected Response:**
```json
{
    "status": "up"
}
```
**Status Code:** 200

---

### Test 2: Successful Calculation (POST)

**Request:**
```
POST https://abc123.execute-api.us-east-1.amazonaws.com/
Content-Type: application/json

{
    "op1": 10.5,
    "op2": 5.5,
    "operation": "+"
}
```

**Expected Response:**
```json
{
    "MessageId": "12345678-1234-1234-1234-123456789012"
}
```
**Status Code:** 200

**CloudWatch Check:**
- Перейдите в Lambda → CalculatorSubscriber → Monitor → Logs
- В последнем Log Stream должно быть: `Calculation: 10.5 + 5.5 = 16.0`

---

### Test 3: Invalid JSON (POST)

**Request:**
```
POST https://abc123.execute-api.us-east-1.amazonaws.com/
Content-Type: application/json

{
    "op1": "not a number",
    "op2": 5.5,
    "operation": "+"
}
```

**Expected Response:**
```json
{
    "detail": "Field 'op1' must be a number, got: str"
}
```
**Status Code:** 400

---

### Test 4: Missing Field (POST)

**Request:**
```
POST https://abc123.execute-api.us-east-1.amazonaws.com/
Content-Type: application/json

{
    "op1": 10,
    "operation": "+"
}
```

**Expected Response:**
```json
{
    "detail": "Missing required field: op2"
}
```
**Status Code:** 400

---

### Test 5: Invalid Operation (POST)

**Request:**
```
POST https://abc123.execute-api.us-east-1.amazonaws.com/
Content-Type: application/json

{
    "op1": 10,
    "op2": 5,
    "operation": "^"
}
```

**Expected Response:**
```json
{
    "MessageId": "12345678-1234-1234-1234-123456789012"
}
```
**Status Code:** 200 (сообщение отправлено в SNS)

**CloudWatch Check:**
- В логах CalculatorSubscriber должна быть ошибка: `ValueError: Unknown operation: ^`

---

## 📊 Критерии приемки

### ✅ Нормальный сценарий
- [ ] POST с корректным JSON → CloudWatch показывает результат вычисления
- [ ] Status code 200
- [ ] Возвращается MessageId

### ✅ Альтернативные сценарии
- [ ] POST с некорректным JSON → Status 400 с описанием ошибки
- [ ] POST с неизвестной операцией → Status 200, но ValueError в CloudWatch Subscriber

### ✅ Дополнительно
- [ ] GET возвращает {"status": "up"}
- [ ] Логирование работает на уровне DEBUG
- [ ] IAM Policy настроена корректно

## 🔍 Полезные команды для CloudWatch

### Просмотр логов Publisher:
```bash
aws logs tail /aws/lambda/CalculatorPublisher --follow
```

### Просмотр логов Subscriber:
```bash
aws logs tail /aws/lambda/CalculatorSubscriber --follow
```

## 🛠 Troubleshooting

### Ошибка: "SNS_TOPIC_ARN environment variable not set"
- Проверьте переменные окружения в Lambda → Configuration → Environment variables

### Ошибка: "Access Denied" при публикации в SNS
- Проверьте IAM Policy для роли CalculatorPublisher
- Убедитесь, что ARN топика в политике совпадает с реальным ARN

### Subscriber не получает сообщения
- Проверьте, что триггер SNS настроен и активен
- Проверьте логи CloudWatch на наличие ошибок

## 📝 Примечания

- **Timeout:** Рекомендуется установить 10 секунд для обеих функций
- **Memory:** Достаточно 128 MB
- **Retry:** SNS автоматически повторяет попытки при ошибках
- **Dead Letter Queue:** Рекомендуется настроить для отслеживания неудачных обработок
