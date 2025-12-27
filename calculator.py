import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.DEBUG)


def lambda_handler(event, context):
    logger.debug(f"Received SNS event: {json.dumps(event)}")
    
    for record in event.get('Records', []):
        try:
            sns_message = record['Sns']['Message']
            logger.debug(f"Processing SNS message: {sns_message}")
            
            data = json.loads(sns_message)
            logger.debug(f"Parsed data: {data}")
            
            op1 = float(data['op1'])
            op2 = float(data['op2'])
            operation = data['operation']
            
            result = calculate(op1, op2, operation)
            
            print(f"Calculation: {op1} {operation} {op2} = {result}")
            logger.info(f"Successfully calculated: {op1} {operation} {op2} = {result}")
            
        except ValueError as ve:
            logger.error(f"ValueError: {ve}")
            raise
        except Exception as e:
            logger.error(f"Error processing record: {e}")
            raise
    
    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps('Processing completed')
    }


def calculate(op1, op2, operation):
    logger.debug(f"Calculating: {op1} {operation} {op2}")
    
    operations = {
        '+': lambda a, b: a + b,
        '-': lambda a, b: a - b,
        '*': lambda a, b: a * b,
        '/': lambda a, b: a / b
    }
    
    if operation not in operations:
        error_msg = f"Unknown operation: {operation}. Supported operations: +, -, *, /"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    result = operations[operation](op1, op2)
    return result
