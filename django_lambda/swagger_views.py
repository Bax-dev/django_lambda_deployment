"""
Custom Swagger views that use CDN resources for Lambda/serverless environments
"""
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.template.response import TemplateResponse
from django.conf import settings
import logging
import json

logger = logging.getLogger(__name__)

# Create schema view
schema_view = get_schema_view(
   openapi.Info(
      title="Django Lambda API",
      default_version='v1',
      description="Django REST API deployed on AWS Lambda with MongoDB Atlas",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)


@xframe_options_exempt
@csrf_exempt
def swagger_ui_view(request):
    try:
        host = request.META.get('HTTP_HOST') or request.META.get('SERVER_NAME', 'localhost')
        
        # Check if we're behind a proxy (API Gateway)
        if 'HTTP_X_FORWARDED_PROTO' in request.META:
            scheme = request.META['HTTP_X_FORWARDED_PROTO']
        elif 'wsgi.url_scheme' in request.META:
            scheme = request.META['wsgi.url_scheme']
        else:
            scheme = 'https' if 'execute-api' in host else 'http'
        
        path_info = request.META.get('PATH_INFO', request.path)
        
        if '/swagger' in path_info:
            base_path = path_info.rsplit('/swagger', 1)[0]
        else:
            base_path = ''
        
        if base_path and not base_path.endswith('/'):
            base_path += '/'
        elif not base_path:
            if 'execute-api' in host:
                base_path = '/Prod/'
        
        schema_url = f"{scheme}://{host}{base_path}swagger.json"
        
        # Get Swagger settings
        swagger_settings = getattr(settings, 'SWAGGER_SETTINGS', {})
        security_definitions = swagger_settings.get('SECURITY_DEFINITIONS', {})
        
        # Use custom template with CDN URLs
        context = {
            'title': 'Django Lambda API - Swagger UI',
            'schema_url': schema_url,
            'SWAGGER_SETTINGS': swagger_settings,
            'USE_SESSION_AUTH': False,
        }
        
        if hasattr(request, 'user'):
            context['user'] = request.user
            context['csrf_token'] = request.META.get('CSRF_COOKIE', '')
        
        # Convert security definitions to JSON for template
        import json
        context['security_definitions_json'] = json.dumps(security_definitions) if security_definitions else '{}'
        
        response = TemplateResponse(
            request,
            'rest_framework_swagger/index.html',
            context
        )
        
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        
        return response
    except Exception as e:
        logger.error(f"Error in swagger_ui_view: {str(e)}", exc_info=True)
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Traceback: {error_details}")
        return HttpResponse(
            f'<html><body><h1>Error loading Swagger UI</h1><p>Error: {str(e)}</p><pre>{error_details}</pre></body></html>',
            status=500,
            content_type='text/html'
        )


@xframe_options_exempt
@csrf_exempt
def schema_json_view(request, format=None):
    """
    Custom schema JSON/YAML view with CORS headers
    """
    try:
        view = schema_view.without_ui(cache_timeout=0)
        response = view(request, format=format)
        
        if hasattr(response, 'render'):
            response.render()
        
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        
        return response
    except Exception as e:
        logger.error(f"Error in schema_json_view: {str(e)}", exc_info=True)
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Traceback: {error_details}")
        return HttpResponse(
            json.dumps({'error': str(e), 'details': error_details}),
            status=500,
            content_type='application/json'
        )


@xframe_options_exempt
@csrf_exempt
def redoc_ui_view(request):
    """
    Custom ReDoc UI view
    """
    try:
        view = schema_view.with_ui('redoc', cache_timeout=0)
        response = view(request)
        
        # Render the response if it's a TemplateResponse
        if hasattr(response, 'render'):
            response.render()
        
        # Add CORS headers
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        
        return response
    except Exception as e:
        logger.error(f"Error in redoc_ui_view: {str(e)}", exc_info=True)
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Traceback: {error_details}")
        return HttpResponse(
            f'<html><body><h1>Error loading ReDoc</h1><p>Error: {str(e)}</p><pre>{error_details}</pre></body></html>',
            status=500,
            content_type='text/html'
        )
