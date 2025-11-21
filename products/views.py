# products/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Product
from .serializers import ProductSerializer

class ProductListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Get a list of all products. Requires authentication.",
        responses={
            200: ProductSerializer(many=True),
            401: openapi.Response(description="Unauthorized - authentication required")
        },
        security=[{'Bearer': []}],
        tags=['Products']
    )
    def get(self, request):
        products = Product.objects.all()  # MongoEngine query
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="Create a new product. Requires authentication.",
        request_body=ProductSerializer,
        responses={
            201: ProductSerializer,
            400: openapi.Response(description="Bad request - validation errors"),
            401: openapi.Response(description="Unauthorized - authentication required")
        },
        security=[{'Bearer': []}],
        tags=['Products']
    )
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, id):
        try:
            return Product.objects.get(id=id)  # MongoEngine query
        except Product.DoesNotExist:
            return None

    @swagger_auto_schema(
        operation_description="Get product details by ID. Requires authentication.",
        responses={
            200: ProductSerializer,
            404: openapi.Response(
                description="Product not found",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'error': openapi.Schema(type=openapi.TYPE_STRING, example='Product not found')
                    }
                )
            ),
            401: openapi.Response(description="Unauthorized - authentication required")
        },
        security=[{'Bearer': []}],
        tags=['Products']
    )
    def get(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(ProductSerializer(product).data)

    @swagger_auto_schema(
        operation_description="Update a product by ID. Requires authentication.",
        request_body=ProductSerializer,
        responses={
            200: ProductSerializer,
            400: openapi.Response(description="Bad request - validation errors"),
            404: openapi.Response(description="Product not found"),
            401: openapi.Response(description="Unauthorized - authentication required")
        },
        security=[{'Bearer': []}],
        tags=['Products']
    )
    def put(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Delete a product by ID. Requires authentication.",
        responses={
            204: openapi.Response(description="Product deleted successfully"),
            404: openapi.Response(description="Product not found"),
            401: openapi.Response(description="Unauthorized - authentication required")
        },
        security=[{'Bearer': []}],
        tags=['Products']
    )
    def delete(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
