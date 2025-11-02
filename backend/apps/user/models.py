# models.py
import os
from django.conf import settings
from django.db import models

# Función para upload_to que reemplaza archivos existentes
def user_profile_upload_to(instance, filename):
    upload_dir = 'user_profiles/'
    path = os.path.join(settings.MEDIA_ROOT, upload_dir, filename)
    if os.path.exists(path):
        os.remove(path)
    return os.path.join(upload_dir, filename)

class User(models.Model):
    nombre = models.CharField(max_length=50, blank=True)
    apellido = models.CharField(max_length=50, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    correo_electronico = models.EmailField(unique=True, blank=True, null=True)
    localidad = models.CharField(max_length=100, blank=True)
    server_ip = models.GenericIPAddressField(blank=True, null=True)
    imagen_perfil = models.ImageField(
        upload_to=user_profile_upload_to,
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.correo_electronico})"