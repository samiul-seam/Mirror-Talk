from rest_framework import serializers
from django.contrib.auth import password_validation
from account.models import CustomUser
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer

class RegisterSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        model = CustomUser
        fields = ('id', 'username', 'email', 'full_name', 'password')

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'full_name', 'bio', 'avatar', 'is_online', 'last_seen', 'ai_reply_enabled', 'date_joined')
        read_only_fields = ('username', 'email', 'is_online', 'last_seen', 'date_joined')

class UserPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('username', 'full_name', 'bio', 'avatar', 'is_online', 'last_seen')

class UserSearchResultSerializer(UserPublicSerializer):
    friendship_status = serializers.SerializerMethodField()

    class Meta(UserPublicSerializer.Meta):
        fields = UserPublicSerializer.Meta.fields + ('friendship_status',)

    def get_friendship_status(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return "none"
        
        user = request.user
        
        if user == obj:
            return "none"
            
        from friends.models import FriendRequest
        
        # Check for accepted friend request (either direction)
        if FriendRequest.objects.filter(from_user=user, to_user=obj, status='accepted').exists() or \
           FriendRequest.objects.filter(from_user=obj, to_user=user, status='accepted').exists():
            return "friends"
            
        # Check for pending sent
        if FriendRequest.objects.filter(from_user=user, to_user=obj, status='pending').exists():
            return "pending_sent"
            
        # Check for pending received
        if FriendRequest.objects.filter(from_user=obj, to_user=user, status='pending').exists():
            return "pending_received"
            
        return "none"

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        return token
