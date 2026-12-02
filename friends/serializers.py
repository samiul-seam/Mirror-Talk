from rest_framework import serializers
from friends.models import FriendRequest
from accounts.models import CustomUser

class MinimalUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'full_name', 'avatar')
        ref_name = 'FriendMinimalUser'

class FriendRequestSerializer(serializers.ModelSerializer):
    from_user = MinimalUserSerializer(read_only=True)
    to_user = MinimalUserSerializer(read_only=True)

    class Meta:
        model = FriendRequest
        fields = ('id', 'from_user', 'to_user', 'status', 'created_at')

class FriendRequestCreateSerializer(serializers.ModelSerializer):
    to_username = serializers.CharField(write_only=True)

    class Meta:
        model = FriendRequest
        fields = ('to_username',)

    def validate(self, attrs):
        to_username = attrs.get('to_username')
        try:
            to_user = CustomUser.objects.get(username=to_username)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError({"to_username": "User not found."})
            
        request = self.context.get('request')
        from_user = request.user
        
        if from_user == to_user:
            raise serializers.ValidationError("Cannot send friend request to yourself.")

        # Check existing requests
        if FriendRequest.objects.filter(from_user=from_user, to_user=to_user).exists():
            raise serializers.ValidationError("Friend request already sent.")
            
        if FriendRequest.objects.filter(from_user=to_user, to_user=from_user).exists():
            raise serializers.ValidationError("Friend request from this user already exists or you are already friends.")

        attrs['to_user'] = to_user
        return attrs

    def create(self, validated_data):
        from_user = self.context['request'].user
        to_user = validated_data['to_user']
        return FriendRequest.objects.create(from_user=from_user, to_user=to_user)
