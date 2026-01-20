# Docker Testing Guide for Lambda Functions

## Quick Start

### Build and Run Tests
```bash
# Build Docker images
docker compose -f docker-compose.test.yml build

# Start containers
docker compose -f docker-compose.test.yml up -d

# Run tests
python3 test_lambda_simple.py

# View logs
docker logs open-ai-calculator-1
docker logs open-ai-lambda-api-1

# Stop containers
docker compose -f docker-compose.test.yml down
```

## Files Structure

```
├── calculator.py              # SNS subscriber Lambda function
├── lambda_api.py             # HTTP API Gateway target Lambda function
├── Dockerfile.lambda_api     # Docker image for lambda_api
├── Dockerfile.calculator     # Docker image for calculator
├── docker-compose.test.yml   # Docker Compose configuration
├── test_lambda_simple.py     # Test suite
├── DOCKER_TEST_REPORT.md     # Full test report
└── DOCKER_TESTING.md         # This file
```

## Manual Testing

### Test lambda_api.py

#### Health Check (GET)
```bash
curl -X POST http://localhost:9000/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "requestContext": {
      "http": {
        "method": "GET"
      }
    }
  }'
```

#### Valid POST Request
```bash
curl -X POST http://localhost:9000/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "requestContext": {
      "http": {
        "method": "POST"
      }
    },
    "body": "{\"op1\": 10, \"op2\": 5, \"operation\": \"+\"}"
  }'
```

#### Invalid POST (String instead of Number)
```bash
curl -X POST http://localhost:9000/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "requestContext": {
      "http": {
        "method": "POST"
      }
    },
    "body": "{\"op1\": \"abc\", \"op2\": 5, \"operation\": \"+\"}"
  }'
```

### Test calculator.py

#### Addition
```bash
curl -X POST http://localhost:9001/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "Records": [
      {
        "Sns": {
          "Message": "{\"op1\": 10, \"op2\": 5, \"operation\": \"+\"}"
        }
      }
    ]
  }'
```

#### Division
```bash
curl -X POST http://localhost:9001/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "Records": [
      {
        "Sns": {
          "Message": "{\"op1\": 20, \"op2\": 4, \"operation\": \"/\"}"
        }
      }
    ]
  }'
```

#### Invalid Operation
```bash
curl -X POST http://localhost:9001/2015-03-31/functions/function/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "Records": [
      {
        "Sns": {
          "Message": "{\"op1\": 10, \"op2\": 5, \"operation\": \"^\"}"
        }
      }
    ]
  }'
```

## Troubleshooting

### Containers not starting
```bash
# Check Docker daemon
docker info

# View all containers
docker ps -a

# Check logs
docker logs open-ai-lambda-api-1
docker logs open-ai-calculator-1
```

### Port already in use
```bash
# Check what's using the port
lsof -i :9000
lsof -i :9001

# Use different ports in docker-compose.test.yml
```

### Connection refused
```bash
# Wait a few seconds for containers to start
sleep 5

# Check container health
docker ps --format "table {{.Names}}\t{{.Status}}"
```

## Test Coverage

| Test Case | Status | Description |
|-----------|--------|-------------|
| GET Health Check | ✅ | Returns `{"status": "up"}` |
| POST Valid Data | ✅ | Validation passes (SNS fails as expected) |
| POST String Data | ✅ | Returns 400 error |
| POST Numeric String | ✅ | Returns 400 error (strict validation) |
| POST Missing Field | ✅ | Returns 400 error |
| Calculator Addition | ✅ | Correct result in logs |
| Calculator Division | ✅ | Correct result in logs |
| Calculator Invalid Op | ✅ | Raises ValueError |

## Notes

- **SNS Publishing**: Will fail in local environment (requires AWS credentials)
- **Validation**: Fully tested and working
- **Logging**: Output visible in container logs
- **Production**: Deploy these exact images to AWS Lambda
