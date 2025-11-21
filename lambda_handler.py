"""
AWS Lambda handler for Django application.
This handler adapts Django ASGI to work with API Gateway events.
"""
import os
import sys
import json
import logging
from mangum import Mangum
from django.core.asgi import get_asgi_application

logger = logging.getLogger()
logger.setLevel(logging.INFO)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_lambda.settings')

django_app = get_asgi_application()

mangum_handler = Mangum(django_app, lifespan="off")


def handler(event, context):
    """
    Lambda handler function that processes API Gateway events.
    """
    import asyncio
    try:
        logger.info(f"Received event: {json.dumps(event)}")
        
        try:
            import nest_asyncio
            nest_asyncio.apply()
        except ImportError:
            pass
        
        try:
            
            loop = asyncio.get_event_loop()
            if loop.is_closed():
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
        except RuntimeError:

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        response = mangum_handler(event, context)
        
        logger.info(f"Response status: {response.get('statusCode')}")
        
        return response
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
            },
            'body': json.dumps({
                'error': 'Internal server error',
                'message': str(e)
            })
        }

