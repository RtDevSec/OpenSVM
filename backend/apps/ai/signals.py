# apps/ai/signals.py
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from apps.hosts.models import SoftwareInstalado
from .models import MitigacionIASoftware

@receiver(m2m_changed, sender=SoftwareInstalado.cves.through)
def crear_mitigacion_pendiente(sender, instance, action, pk_set, **kwargs):
    if action == "post_add":
        for cve_id in pk_set:
            MitigacionIASoftware.objects.get_or_create(
                software=instance,
                cve_id=cve_id,
                defaults={"estado": "pending"}
            )
