from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class CitySelection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    city = models.CharField(max_length=100)
    selected_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user or 'Anonymous'} - {self.city}"
