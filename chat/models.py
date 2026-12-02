from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

class Conversation(models.Model):
    members = models.ManyToManyField(User, through="ChatMember", related_name="conversations")
    last_message_at = models.DateTimeField(null=True, blank=True)

class ChatMember(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="memberships")
    ai_enabled = models.BooleanField(default=False)  # ei chat e user er AI on/off
    last_processed_message_id = models.PositiveIntegerField(default=0)  # watermark

    class Meta:
        unique_together = ("conversation", "user")

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
    is_ai = models.BooleanField(default=False)  # true hole sender er hoye AI bolse
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)