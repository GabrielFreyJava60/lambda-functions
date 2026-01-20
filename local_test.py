"""
Локальное тестирование Lambda функций
Запуск: python3 local_test.py

Примечание: Для полного теста с SNS требуется boto3 (pip install boto3)
Этот скрипт тестирует логику валидации и вычислений без AWS зависимостей
"""

import json
import sys
import os
from unittest.mock import MagicMock, patch

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(__file__))

# Мокаем boto3 для локального тестирования
sys.modules['boto3'] = MagicMock()
sys.modules['botocore'] = MagicMock()
sys.modules['botocore.exceptions'] = MagicMock()


def test_lambda_api():
    """Тестирование Lambda Publisher"""
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ LAMBDA PUBLISHER (lambda_api.py)")
    print("="*60)
    
    # Импортируем функцию
    from lambda_api import lambda_handler, validate_request
    
    # Test 1: GET request
    print("\n[Test 1] GET request - Health Check")
    event = {
        'requestContext': {'http': {'method': 'GET'}},
        'httpMethod': 'GET'
    }
    result = lambda_handler(event, None)
    print(f"Status: {result['statusCode']}")
    print(f"Response: {result['body']}")
    assert result['statusCode'] == 200
    assert json.loads(result['body']) == {'status': 'up'}
    print("✅ PASSED")
    
    # Test 2: Validation - correct data
    print("\n[Test 2] Validation - Correct Data")
    body = {"op1": 10.5, "op2": 5.5, "operation": "+"}
    error = validate_request(body)
    print(f"Error: {error}")
    assert error is None
    print("✅ PASSED")
    
    # Test 3: Validation - missing field
    print("\n[Test 3] Validation - Missing Field")
    body = {"op1": 10, "operation": "+"}
    error = validate_request(body)
    print(f"Error: {error}")
    assert error == "Missing required field: op2"
    print("✅ PASSED")
    
    # Test 4: Validation - wrong type for op1
    print("\n[Test 4] Validation - Wrong Type for op1")
    body = {"op1": "not a number", "op2": 5, "operation": "+"}
    error = validate_request(body)
    print(f"Error: {error}")
    assert "must be a number" in error
    print("✅ PASSED")
    
    # Test 5: Validation - operation is not string
    print("\n[Test 5] Validation - Operation Not String")
    body = {"op1": 10, "op2": 5, "operation": 123}
    error = validate_request(body)
    print(f"Error: {error}")
    assert "must be a string" in error
    print("✅ PASSED")
    
    # Test 6: Validation - empty operation
    print("\n[Test 6] Validation - Empty Operation")
    body = {"op1": 10, "op2": 5, "operation": "   "}
    error = validate_request(body)
    print(f"Error: {error}")
    assert "cannot be empty" in error
    print("✅ PASSED")
    
    # Test 7: POST with invalid JSON
    print("\n[Test 7] POST - Invalid JSON")
    event = {
        'requestContext': {'http': {'method': 'POST'}},
        'httpMethod': 'POST',
        'body': '{invalid json}'
    }
    result = lambda_handler(event, None)
    print(f"Status: {result['statusCode']}")
    print(f"Response: {result['body']}")
    assert result['statusCode'] == 400
    assert 'Invalid JSON' in result['body']
    print("✅ PASSED")
    
    # Test 8: POST with missing field (without SNS publishing)
    print("\n[Test 8] POST - Missing Field")
    event = {
        'requestContext': {'http': {'method': 'POST'}},
        'httpMethod': 'POST',
        'body': json.dumps({"op1": 10, "operation": "+"})
    }
    result = lambda_handler(event, None)
    print(f"Status: {result['statusCode']}")
    print(f"Response: {result['body']}")
    assert result['statusCode'] == 400
    assert 'Missing required field: op2' in result['body']
    print("✅ PASSED")
    
    # Test 9: Numbers as strings (should be valid)
    print("\n[Test 9] Validation - Numbers as Strings")
    body = {"op1": "10.5", "op2": "5.5", "operation": "+"}
    error = validate_request(body)
    print(f"Error: {error}")
    assert error is None
    print("✅ PASSED")
    
    print("\n" + "="*60)
    print("ВСЕ ТЕСТЫ PUBLISHER ПРОЙДЕНЫ ✅")
    print("="*60)


def test_calculator():
    """Тестирование Lambda Subscriber"""
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ LAMBDA SUBSCRIBER (calculator.py)")
    print("="*60)
    
    # Импортируем функцию
    from calculator import calculate, lambda_handler
    
    # Test 1: Addition
    print("\n[Test 1] Addition")
    result = calculate(10.5, 5.5, '+')
    print(f"10.5 + 5.5 = {result}")
    assert result == 16.0
    print("✅ PASSED")
    
    # Test 2: Subtraction
    print("\n[Test 2] Subtraction")
    result = calculate(100, 25, '-')
    print(f"100 - 25 = {result}")
    assert result == 75.0
    print("✅ PASSED")
    
    # Test 3: Multiplication
    print("\n[Test 3] Multiplication")
    result = calculate(7, 6, '*')
    print(f"7 * 6 = {result}")
    assert result == 42.0
    print("✅ PASSED")
    
    # Test 4: Division
    print("\n[Test 4] Division")
    result = calculate(20, 4, '/')
    print(f"20 / 4 = {result}")
    assert result == 5.0
    print("✅ PASSED")
    
    # Test 5: Unknown operation
    print("\n[Test 5] Unknown Operation")
    try:
        result = calculate(10, 5, '^')
        print("❌ FAILED - Should raise ValueError")
    except ValueError as e:
        print(f"ValueError raised: {e}")
        assert "Unknown operation" in str(e)
        print("✅ PASSED")
    
    # Test 6: Negative numbers
    print("\n[Test 6] Negative Numbers")
    result = calculate(-15.5, 3.5, '*')
    print(f"-15.5 * 3.5 = {result}")
    assert result == -54.25
    print("✅ PASSED")
    
    # Test 7: Full Lambda handler with SNS event
    print("\n[Test 7] Full Lambda Handler - SNS Event")
    event = {
        'Records': [
            {
                'Sns': {
                    'Message': json.dumps({
                        'op1': 10,
                        'op2': 5,
                        'operation': '+'
                    })
                }
            }
        ]
    }
    result = lambda_handler(event, None)
    print(f"Handler result: {result}")
    assert result['statusCode'] == 200
    print("✅ PASSED")
    
    # Test 8: Multiple records
    print("\n[Test 8] Multiple SNS Records")
    event = {
        'Records': [
            {
                'Sns': {
                    'Message': json.dumps({
                        'op1': 10,
                        'op2': 5,
                        'operation': '+'
                    })
                }
            },
            {
                'Sns': {
                    'Message': json.dumps({
                        'op1': 20,
                        'op2': 4,
                        'operation': '/'
                    })
                }
            }
        ]
    }
    result = lambda_handler(event, None)
    print(f"Handler result: {result}")
    assert result['statusCode'] == 200
    print("✅ PASSED")
    
    print("\n" + "="*60)
    print("ВСЕ ТЕСТЫ SUBSCRIBER ПРОЙДЕНЫ ✅")
    print("="*60)


if __name__ == '__main__':
    try:
        # Запускаем тесты
        test_lambda_api()
        test_calculator()
        
        print("\n" + "="*60)
        print("🎉 ВСЕ ТЕСТЫ УСПЕШНО ПРОЙДЕНЫ! 🎉")
        print("="*60)
        print("\nРекомендации:")
        print("1. Загрузите lambda_api.py в AWS Lambda Publisher")
        print("2. Загрузите calculator.py в AWS Lambda Subscriber")
        print("3. Настройте SNS Topic и API Gateway")
        print("4. См. LAMBDA_DEPLOYMENT.md для подробных инструкций")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ ТЕСТ НЕ ПРОШЕЛ: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
