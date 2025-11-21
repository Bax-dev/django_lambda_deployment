# accounts/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import JSONParser
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .serializers import RegisterSerializer, LoginSerializer
import json
import logging

logger = logging.getLogger(__name__)

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(APIView):
    parser_classes = [JSONParser]
    
    @swagger_auto_schema(
        operation_description="Register a new user account",
        request_body=RegisterSerializer,
        responses={
            201: openapi.Response(
                description="User registered successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING, example='User registered successfully')
                    }
                )
            ),
            400: openapi.Response(
                description="Bad request - validation errors",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'username': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
                        'email': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
                        'password': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING))
                    }
                )
            ),
            500: openapi.Response(description="Internal server error")
        },
        tags=['Authentication']
    )
    def post(self, request):
        # Get data - DRF should parse it automatically
        try:
            # Check if request.data exists and has content
            data = {}
            if hasattr(request, 'data'):
                # request.data might be a dict (even if empty) or a QueryDict
                if isinstance(request.data, dict) and request.data:
                    data = request.data
                elif hasattr(request.data, 'dict') and request.data.dict():
                    data = request.data.dict()
            
            # If no data, try parsing body directly
            if not data and hasattr(request, 'body'):
                try:
                    body = request.body
                    if isinstance(body, bytes):
                        body = body.decode('utf-8')
                    if body:
                        data = json.loads(body)
                except (json.JSONDecodeError, AttributeError, UnicodeDecodeError) as e:
                    logger.warning(f"Failed to parse body: {e}")
            
            serializer = RegisterSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"RegisterView error: {str(e)}", exc_info=True)
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    parser_classes = [JSONParser]
    
    @swagger_auto_schema(
        operation_description="Login and receive JWT authentication token",
        request_body=LoginSerializer,
        responses={
            200: openapi.Response(
                description="Login successful",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'username': openapi.Schema(type=openapi.TYPE_STRING, example='john_doe'),
                        'token': openapi.Schema(type=openapi.TYPE_STRING, example='eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...')
                    }
                )
            ),
            400: openapi.Response(
                description="Bad request - invalid credentials or validation errors",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'username': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
                        'password': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING)),
                        'non_field_errors': openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Schema(type=openapi.TYPE_STRING))
                    }
                )
            ),
            500: openapi.Response(description="Internal server error")
        },
        tags=['Authentication']
    )
    def post(self, request):
        # Get data - DRF should parse it automatically
        try:
            # Check if request.data exists and has content
            data = {}
            if hasattr(request, 'data'):
                # request.data might be a dict (even if empty) or a QueryDict
                if isinstance(request.data, dict) and request.data:
                    data = request.data
                elif hasattr(request.data, 'dict') and request.data.dict():
                    data = request.data.dict()
            
            # If no data, try parsing body directly
            if not data and hasattr(request, 'body'):
                try:
                    body = request.body
                    if isinstance(body, bytes):
                        body = body.decode('utf-8')
                    if body:
                        data = json.loads(body)
                except (json.JSONDecodeError, AttributeError, UnicodeDecodeError) as e:
                    logger.warning(f"Failed to parse body: {e}")
            
            serializer = LoginSerializer(data=data)
            if serializer.is_valid():
                return Response(serializer.validated_data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"LoginView error: {str(e)}", exc_info=True)
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
