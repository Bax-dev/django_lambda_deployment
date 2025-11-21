
from django.utils.deprecation import MiddlewareMixin


class SwaggerCORSMiddleware(MiddlewareMixin):
    """
    Middleware to add CORS headers for Swagger UI endpoints
    """
    def process_response(self, request, response):
        if request.path.startswith('/swagger') or request.path.startswith('/redoc') or request.path.startswith('/docs'):
            response['Access-Control-Allow-Origin'] = '*'
            response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
            response['X-Frame-Options'] = 'SAMEORIGIN'
        return response

