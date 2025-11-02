from django.db import models

class Event(models.Model):
    name = models.CharField(max_length=200)
    start = models.DateTimeField(null=True, blank=True)
    end = models.DateTimeField(null=True, blank=True)
    details = models.TextField(blank=True, null=True)
    color = models.CharField(max_length=50, default='blue')

    def __str__(self):
        return self.name