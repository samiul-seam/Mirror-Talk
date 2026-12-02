from rest_framework import generics, permissions, viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.utils import timezone
from account.serializers import (
    UserSerializer, UserPublicSerializer, UserSearchResultSerializer
)
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

CustomUser = get_user_model()

class UserPagination(PageNumberPagination):
    page_size = 20

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for User operations.
    Supports reading users, searching, and managing own profile.
    """
    queryset = CustomUser.objects.all()
    permission_classes = (permissions.IsAuthenticated,)
    pagination_class = UserPagination
    lookup_field = 'username'

    def get_serializer_class(self):
        if self.action == 'list':
            return UserSearchResultSerializer
        if self.action in ['me', 'partial_update']:
            return UserSerializer
        return UserPublicSerializer

    def get_queryset(self):
        qs = CustomUser.objects.exclude(id=self.request.user.id)
        if self.action == 'list':
            q = self.request.query_params.get('q', '')
            if q:
                return qs.filter(
                    Q(username__icontains=q) | Q(full_name__icontains=q)
                )
            return qs
        return qs

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        if request.method == 'GET':
            serializer = self.get_serializer(request.user)
            return Response(serializer.data)
        elif request.method == 'PATCH':
            serializer = self.get_serializer(request.user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def logout(self, request):
        user = request.user
        user.is_online = False
        user.last_seen = timezone.now()
        user.save(update_fields=['is_online', 'last_seen'])

        try:
            from presence.redis_client import set_offline
            set_offline(user.id)
        except Exception:
            pass

        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
