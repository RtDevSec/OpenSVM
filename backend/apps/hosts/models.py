from django.db import models
from django.db.models import Q
import secrets
from django.utils import timezone

class Host(models.Model):
    SISTEMA_CHOICES = [
        ('Windows', 'Windows'),
        ('macOS', 'macOS'),
        ('Linux', 'Linux'),
    ]
    hostname = models.CharField(max_length=150, unique=True)
    ip = models.GenericIPAddressField(unique=True)
    sistema_operativo = models.CharField(max_length=10, choices=SISTEMA_CHOICES)
    serial_number = models.CharField(max_length=100, blank=True, null=True)
    mac_address = models.CharField(max_length=17, blank=True, null=True)
    api_token = models.CharField(max_length=255, blank=True, null=True, unique=True)
    last_heartbeat = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['serial_number'], condition=Q(serial_number__isnull=False), name='unique_serial_number'),
            models.UniqueConstraint(fields=['mac_address'], condition=Q(mac_address__isnull=False), name='unique_mac_address')
        ]

    def __str__(self):
        return f"{self.hostname} ({self.sistema_operativo})"

    @property
    def is_online(self):
        if not self.last_heartbeat:
            return False
        delta = timezone.now() - self.last_heartbeat
        return delta.total_seconds() < 90

    def save(self, *args, **kwargs):
        if not self.api_token:
            self.api_token = secrets.token_hex(32)

        # Normaliza campos vacíos a None
        if self.serial_number == '':
            self.serial_number = None
        if self.mac_address == '':
            self.mac_address = None

        super().save(*args, **kwargs)



class CVE(models.Model):
    cve_id = models.CharField(max_length=20, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    severidad = models.CharField(max_length=20)
    published_date = models.DateTimeField(blank=True, null=True)
    referencias = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.cve_id


def determinar_criticidad(cves):
    severidades = [cve.get('severity', '').lower() for cve in cves]
    prioridad = ['critica', 'alta', 'media', 'baja']
    for p in prioridad:
        if p in severidades:
            return p
    return 'baja'


class SoftwareInstalado(models.Model):
    host = models.ForeignKey(Host, on_delete=models.CASCADE, related_name='softwares')
    nombre = models.CharField(max_length=255)
    version = models.CharField(max_length=50)
    cve_detectado = models.BooleanField(default=False)
    criticidad = models.CharField(max_length=20, choices=[
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('critica', 'Crítica'),
    ], default='baja')
    cve_info = models.JSONField(default=list, blank=True, null=True)
    cves = models.ManyToManyField(CVE, blank=True)
    ultima_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nombre} {self.version} - {self.host.hostname}"


class SoftwareCambio(models.Model):
    TIPO_CAMBIO_CHOICES = [
        ('instalado', 'Instalado'),
        ('actualizado', 'Actualizado'),
        ('desinstalado', 'Desinstalado'),
    ]
    host = models.ForeignKey(Host, on_delete=models.CASCADE, related_name='cambios')
    nombre = models.CharField(max_length=255)
    tipo_cambio = models.CharField(max_length=20, choices=TIPO_CAMBIO_CHOICES)
    version_anterior = models.CharField(max_length=50, null=True, blank=True)
    version_nueva = models.CharField(max_length=50, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.tipo_cambio} ({self.host.hostname})"




# MODULO DE NOTIFICACIONES DEL HOST

class Notification(models.Model):
    TIPO_CHOICES = [
        ('info', 'Info'),
        ('success', 'Success'),
        ('error', 'Error'),
    ]

    host = models.ForeignKey(Host, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    message = models.TextField()
    level = models.CharField(max_length=20, choices=TIPO_CHOICES, default='info')
    timestamp = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        host_str = self.host.hostname if self.host else "General"
        return f"[{self.level.upper()}] {host_str}: {self.message} ({self.timestamp})"