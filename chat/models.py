from django.db import models
from django.contrib.auth.models import User

class PrivateRoom(models.Model):
    """၂ ယောက်ထဲ သီးသန့်ဝင်ခွင့်ရှိသော အခန်း"""
    name = models.CharField(max_length=100, unique=True)
    user1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rooms_as_user1')
    user2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rooms_as_user2')
    created_at = models.DateTimeField(auto_now_add=True)

    def has_access(self, user):
        """တခြားလူ Link ရရင်တောင် ဝင်မရအောင် စစ်ပေးမည့် Function"""
        return user in (self.user1, self.user2)

    def __str__(self):
        return f"{self.name} ({self.user1.username} & {self.user2.username})"


class Message(models.Model):
    """စာသား (Text) နှင့် အသံဖိုင် (Voice Note) သိမ်းရန်"""
    room = models.ForeignKey(PrivateRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(blank=True, null=True)
    voice_file = models.FileField(upload_to='voice_notes/', blank=True, null=True)
    duration = models.CharField(max_length=10, blank=True, default="0:00")
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']
