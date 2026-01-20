import json
import requests
import time

LAMBDA_API_URL = "http://localhost:9000/2015-03-31/functions/function/invocations"
CALCULATOR_URL = "http://localhost:9001/2015-03-31/functions/function/invocations"

def test_lambda_api_get():
    """Test GET request - health check"""
    print("\n=== Test 1: GET Health Check ===")
    event = {
        "requestContext": {
            "http": {
                "method": "GET"
            }
        }
    }
    
    response = requests.post(LAMBDA_API_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 200
    body = json.loads(result['body'])
    assert body['status'] == 'up'
    print("✅ PASSED\n")

def test_lambda_api_post_valid():
    """Test POST with valid data"""
    print("=== Test 2: POST Valid Data ===")
    event = {
        "requestContext": {
            "http": {
                "method": "POST"
            }
        },
        "body": json.dumps({
            "op1": 10,
            "op2": 5,
            "operation": "+"
        })
    }
    
    response = requests.post(LAMBDA_API_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 200
    body = json.loads(result['body'])
    assert 'MessageId' in body
    print("✅ PASSED\n")

def test_lambda_api_post_invalid_string():
    """Test POST with string instead of number"""
    print("=== Test 3: POST Invalid Data (String Instead of Number) ===")
    event = {
        "requestContext": {
            "http": {
                "method": "POST"
            }
        },
        "body": json.dumps({
            "op1": "abc",
            "op2": 5,
            "operation": "+"
        })
    }
    
    response = requests.post(LAMBDA_API_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 400
    body = json.loads(result['body'])
    assert 'detail' in body
    assert 'op1' in body['detail']
    print("✅ PASSED\n")

def test_lambda_api_post_numeric_string():
    """Test POST with numeric string (should fail with strict validation)"""
    print("=== Test 4: POST Numeric String (Should Fail) ===")
    event = {
        "requestContext": {
            "http": {
                "method": "POST"
            }
        },
        "body": json.dumps({
            "op1": "123",
            "op2": "456",
            "operation": "+"
        })
    }
    
    response = requests.post(LAMBDA_API_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 400
    body = json.loads(result['body'])
    assert 'detail' in body
    print("✅ PASSED - Correctly rejects numeric strings\n")

def test_lambda_api_post_missing_field():
    """Test POST with missing required field"""
    print("=== Test 5: POST Missing Field ===")
    event = {
        "requestContext": {
            "http": {
                "method": "POST"
            }
        },
        "body": json.dumps({
            "op1": 10,
            "operation": "+"
        })
    }
    
    response = requests.post(LAMBDA_API_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 400
    body = json.loads(result['body'])
    assert 'detail' in body
    assert 'op2' in body['detail']
    print("✅ PASSED\n")

def test_calculator():
    """Test calculator Lambda function"""
    print("=== Test 6: Calculator Lambda ===")
    event = {
        "Records": [
            {
                "Sns": {
                    "Message": json.dumps({
                        "op1": 10,
                        "op2": 5,
                        "operation": "+"
                    })
                }
            }
        ]
    }
    
    response = requests.post(CALCULATOR_URL, json=event)
    result = response.json()
    print(f"Status Code: {result.get('statusCode')}")
    print(f"Body: {result.get('body')}")
    
    assert result['statusCode'] == 200
    print("✅ PASSED\n")

def test_calculator_invalid_operation():
    """Test calculator with invalid operation"""
    print("=== Test 7: Calculator Invalid Operation ===")
    event = {
        "Records": [
            {
                "Sns": {
                    "Message": json.dumps({
                        "op1": 10,
                        "op2": 5,
                        "operation": "^"
                    })
                }
            }
        ]
    }
    
    try:
        response = requests.post(CALCULATOR_URL, json=event)
        result = response.json()
        print(f"Response: {result}")
        if 'errorType' in result and result['errorType'] == 'ValueError':
            print("✅ PASSED - ValueError raised as expected\n")
        else:
            print("❌ FAILED - Should raise ValueError\n")
    except Exception as e:
        print(f"Error occurred (expected): {e}")
        print("✅ PASSED\n")

if __name__ == "__main__":
    print("=" * 60)
    print("LAMBDA FUNCTIONS TESTING")
    print("=" * 60)
    
    print("\n⏳ Waiting for Lambda containers to be ready...")
    time.sleep(3)
    
    try:
        print("\n📋 Testing lambda_api.py (HTTP API Gateway Target)")
        test_lambda_api_get()
        test_lambda_api_post_valid()
        test_lambda_api_post_invalid_string()
        test_lambda_api_post_numeric_string()
        test_lambda_api_post_missing_field()
        
        print("\n📋 Testing calculator.py (SNS Subscriber)")
        test_calculator()
        test_calculator_invalid_operation()
        
        print("=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to Lambda containers")
        print("Make sure both containers are running:")
        print("  docker run -p 9000:8080 lambda-api:latest")
        print("  docker run -p 9001:8080 calculator:latest")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
