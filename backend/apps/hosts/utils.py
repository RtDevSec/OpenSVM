from django.core.management.base import BaseCommand
from models import SoftwareInstalado  # Asegúrate de que el path es correcto
from .api_software import consultar_cves_por_software  # función ya preparada con caché

class Command(BaseCommand):
    help = "Verifica y actualiza los CVEs de todo el software instalado en el sistema."

    def handle(self, *args, **options):
        softwares = SoftwareInstalado.objects.all()

        for sw in softwares:
            cves = consultar_cves_por_software(sw.nombre, sw.version)
            if cves:
                sw.cve_detectado = True
                sw.cve_info = cves
                severidades = [c.get("severity", "").lower() for c in cves]
                sw.criticidad = self._determinar_criticidad(severidades)
            else:
                sw.cve_detectado = False
                sw.cve_info = []
                sw.criticidad = "baja"

            sw.save()
            self.stdout.write(self.style.SUCCESS(f"✔ {sw.nombre} {sw.version} → {sw.criticidad}"))

    def _determinar_criticidad(self, severidades):
        if "critical" in severidades:
            return "critica"
        elif "high" in severidades:
            return "alta"
        elif "medium" in severidades:
            return "media"
        return "baja"
