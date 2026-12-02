from django.urls import path, include
from rest_framework_nested import routers

from account.views import UserViewSet

router = routers.DefaultRouter()
router.register('users', UserViewSet, basename='user')


urlpatterns = [
    path('', include(router.urls)),
]