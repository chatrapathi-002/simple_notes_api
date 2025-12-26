from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Tags(models.Model):
    name = models.CharField(max_length=30)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags')

    class Meta:
        unique_together = ("name", "user")

    def __str__(self):
        return self.name

class Notes(models.Model):
    title = models.CharField(max_length=100, null=True)
    content = models.TextField(null=True)
    tags = models.ForeignKey(Tags, on_delete=models.CASCADE, null=True,blank=True, related_name='notes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes')

    def __str__(self):
        return self.title