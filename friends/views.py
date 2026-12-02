from rest_framework import viewsets, permissions, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from friends.models import FriendRequest
from friends.serializers import FriendRequestSerializer, FriendRequestCreateSerializer, MinimalUserSerializer
from accounts.models import CustomUser

class FriendRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing friend requests.
    Supports list, create, destroy(cancel), accept, and reject.
    """
    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.action == 'create':
            return FriendRequestCreateSerializer
        return FriendRequestSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return FriendRequest.objects.none()
        qs = FriendRequest.objects.all()
        # In list view, allow filtering by incoming or outgoing
        if self.action == 'list':
            req_type = self.request.query_params.get('type', 'incoming')
            if req_type == 'outgoing':
                return qs.filter(from_user=self.request.user, status='pending')
            # default to incoming
            return qs.filter(to_user=self.request.user, status='pending')
        
        # For actions like accept/reject/cancel, allow access to relevant requests
        return qs.filter(
            Q(from_user=self.request.user) | Q(to_user=self.request.user)
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        friend_request = serializer.save()
        response_serializer = FriendRequestSerializer(friend_request)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        # Cancel a pending sent request
        instance = self.get_object()
        if instance.from_user != request.user or instance.status != 'pending':
            return Response({"error": "Cannot cancel this request."}, status=status.HTTP_400_BAD_REQUEST)
        
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        instance = self.get_object()
        if instance.to_user != request.user or instance.status != 'pending':
            return Response({"error": "Cannot accept this request."}, status=status.HTTP_400_BAD_REQUEST)
            
        instance.status = 'accepted'
        instance.responded_at = timezone.now()
        instance.save()
        return Response({"message": "Friend request accepted."})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        instance = self.get_object()
        if instance.to_user != request.user or instance.status != 'pending':
            return Response({"error": "Cannot reject this request."}, status=status.HTTP_400_BAD_REQUEST)
            
        instance.status = 'rejected'
        instance.responded_at = timezone.now()
        instance.save()
        return Response({"message": "Friend request rejected."})

class FriendViewSet(viewsets.GenericViewSet, mixins.ListModelMixin, mixins.DestroyModelMixin, mixins.RetrieveModelMixin):
    """
    ViewSet for listing friends, viewing a friend, and unfriending.
    """
    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MinimalUserSerializer
        return FriendRequestSerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return FriendRequest.objects.none()
        return FriendRequest.objects.filter(
            (Q(from_user=self.request.user) | Q(to_user=self.request.user)),
            status='accepted'
        )

    def get_object(self):
        pk = self.kwargs['pk']
        friend_request = get_object_or_404(
            FriendRequest,
            Q(from_user=self.request.user) | Q(to_user=self.request.user),
            status='accepted',
            pk=pk
        )
        friend_user = friend_request.from_user if friend_request.to_user == self.request.user else friend_request.to_user
        return friend_user

    def retrieve(self, request, pk=None):
        friend_user = self.get_object()
        return Response(MinimalUserSerializer(friend_user).data)

    def destroy(self, request, pk=None):
        friend_request = get_object_or_404(
            FriendRequest,
            Q(from_user=request.user) | Q(to_user=request.user),
            status='accepted',
            pk=pk
        )
        friend_request.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
