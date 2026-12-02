from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

class MemoryCandidate(models.Model):  # pending draft, default unsigned
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    conversation = models.ForeignKey("chat.Conversation", on_delete=models.CASCADE)
    text = models.TextField()
    kind = models.CharField(max_length=20, default="fact")
    created_at = models.DateTimeField(auto_now_add=True)

class Memory(models.Model):  # approved memory
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    embedding = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):  # temporary, deleted when done
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    from_user = models.ForeignKey(User, null=True, on_delete=models.SET_NULL, related_name="+")
    conversation = models.ForeignKey("chat.Conversation", null=True, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)