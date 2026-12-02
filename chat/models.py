from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

class Conversation(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="conversations")
    friend = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
    ai_enabled = models.BooleanField(default=False)
    last_processed_message_id = models.PositiveIntegerField(default=0)  # watermark
    last_message_at = models.DateTimeField(null=True, blank=True)

class Message(models.Model):
    SENDER = [("user", "user"), ("friend", "friend"), ("ai", "ai")]
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender_type = models.CharField(max_length=10, choices=SENDER)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)