from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

CustomUser = get_user_model()

class FriendRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )

    from_user = models.ForeignKey(CustomUser, related_name='sent_requests', on_delete=models.CASCADE)
    to_user = models.ForeignKey(CustomUser, related_name='received_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('from_user', 'to_user')

    def clean(self):
        if self.from_user == self.to_user:
            raise ValidationError("You cannot send a friend request to yourself.")
            
        if self.status == 'pending':
            # Prevent duplicate reverse pending requests
            reverse_pending = FriendRequest.objects.filter(
                from_user=self.to_user, 
                to_user=self.from_user, 
                status='pending'
            ).exists()
            
            if reverse_pending:
                raise ValidationError("There is already a pending friend request from this user.")
                
            # Prevent if they are already friends
            already_friends = FriendRequest.objects.filter(
                from_user=self.to_user, 
                to_user=self.from_user, 
                status='accepted'
            ).exists()
            
            if already_friends:
                raise ValidationError("You are already friends.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
