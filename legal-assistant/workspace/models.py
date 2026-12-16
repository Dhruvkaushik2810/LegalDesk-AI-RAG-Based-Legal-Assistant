from django.db import models
from django.conf import settings
class Document(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name=models.CharField(max_length=255)
    created=models.DateTimeField(auto_now_add=True)
class Chunk(models.Model):
    document=models.ForeignKey(Document,on_delete=models.CASCADE,related_name='chunks')
    page=models.PositiveIntegerField()
    text=models.TextField()
class Message(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    question=models.TextField()
    answer=models.TextField()
    created=models.DateTimeField(auto_now_add=True)
