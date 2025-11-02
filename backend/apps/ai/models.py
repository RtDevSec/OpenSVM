from django.db import models
from apps.hosts.models import SoftwareInstalado

class MitigacionIASoftware(models.Model):
    software = models.ForeignKey(
        SoftwareInstalado,
        on_delete=models.CASCADE,
        related_name="mitigaciones"
    )
    cve_id = models.CharField(max_length=20)
    mitigacion_texto = models.TextField(blank=True, null=True)
    ultima_actualizacion = models.DateTimeField(auto_now=True)
    estado = models.CharField(
        max_length=20,
        default="pendiente",
        choices=[
            ("pendiente", "Pendiente"),
            ("en_proceso", "En proceso"),
            ("completado", "Completado")
        ]
    )

    class Meta:
        unique_together = ("software", "cve_id")

    def __str__(self):
        return f"{self.software} - {self.cve_id}"