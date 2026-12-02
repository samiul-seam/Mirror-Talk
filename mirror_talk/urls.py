from django.contrib import admin
from django.urls import path, include
from .views import api_route_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', api_route_view),
    path('api/' , include('api.urls'), name='api-root'),
    path("api-auth/", include("rest_framework.urls"))
]
