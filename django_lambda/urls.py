from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from .swagger_views import swagger_ui_view, redoc_ui_view, schema_json_view

schema_view = get_schema_view(
   openapi.Info(
      title="Django Lambda API",
      default_version='v1',
      description="Django REST API deployed on AWS Lambda with MongoDB Atlas",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/', include('accounts.urls')),
    path('api/products/', include('products.urls')),
    
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_json_view, name='schema-json'),
    re_path(r'^swagger/$', swagger_ui_view, name='schema-swagger-ui'),
    re_path(r'^redoc/$', redoc_ui_view, name='schema-redoc'),
    re_path(r'^docs/$', swagger_ui_view, name='schema-swagger-ui-docs'),  
]
