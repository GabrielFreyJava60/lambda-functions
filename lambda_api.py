import json
import logging
import os
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

sns_client = boto3.client('sns')


def lambda_handler(event, context):
    logger.debug(f"Received event: {json.dumps(event)}")
    
    http_method = event.get('requestContext', {}).get('http', {}).get('method') or event.get('httpMethod')
    
    if http_method == 'GET':
        logger.debug("Processing GET request - health check")
        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'status': 'up'})
        }
    
    if http_method == 'POST':
        logger.debug("Processing POST request")
        
        try:
            if isinstance(event.get('body'), str):
                body = json.loads(event['body'])
            else:
                body = event.get('body', {})
        except (json.JSONDecodeError, TypeError) as e:
            logger.error(f"Invalid JSON in request body: {e}")
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'detail': 'Invalid JSON format'})
            }
        
        validation_error = validate_request(body)
        if validation_error:
            logger.error(f"Validation error: {validation_error}")
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'detail': validation_error})
            }
        
        try:
            sns_topic_arn = os.environ.get('SNS_TOPIC_ARN')
            if not sns_topic_arn:
                raise ValueError("SNS_TOPIC_ARN environment variable not set")
            
            logger.debug(f"Publishing to SNS topic: {sns_topic_arn}")
            logger.debug(f"Message data: {body}")
            
            response = sns_client.publish(
                TopicArn=sns_topic_arn,
                Message=json.dumps(body),
                Subject='Calculator Operation'
            )
            
            message_id = response['MessageId']
            logger.debug(f"Successfully published message with ID: {message_id}")
            
            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'MessageId': message_id})
            }
            
        except (ClientError, ValueError) as e:
            logger.error(f"SNS publish error: {e}")
            return {
                'statusCode': 500,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'detail': f'SNS publish failed: {str(e)}'})
            }
    
    logger.warning(f"Unsupported HTTP method: {http_method}")
    return {
        'statusCode': 405,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps({'detail': 'Method not allowed'})
    }


def validate_request(body):
    if not isinstance(body, dict):
        return "Request body must be a JSON object"
    
    required_fields = ['op1', 'op2', 'operation']
    for field in required_fields:
        if field not in body:
            return f"Missing required field: {field}"
    
    if not isinstance(body['op1'], (int, float)):
        return f"Field 'op1' must be a number, got: {type(body['op1']).__name__}"
    
    if not isinstance(body['op2'], (int, float)):
        return f"Field 'op2' must be a number, got: {type(body['op2']).__name__}"
    
    try:
        float(body['op1'])
        float(body['op2'])
    except (ValueError, TypeError, OverflowError):
        return "Field 'op1' or 'op2' contains invalid numeric value"
    
    if not isinstance(body['operation'], str):
        return f"Field 'operation' must be a string, got: {type(body['operation']).__name__}"
    
    if not body['operation'].strip():
        return "Field 'operation' cannot be empty"
    
    logger.debug("Validation passed")
    return None
