from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.db import transaction
from rest_framework.generics import RetrieveAPIView

from .models import Host, SoftwareInstalado, SoftwareCambio, determinar_criticidad
from apps.ai.models import MitigacionIASoftware
from apps.ai.utils import generar_mitigacion_ia
from .api_rest_nvd import consultar_nvd
from .serializers import SoftwareInstaladoSerializer

# ====================== API: Reporte completo de software ======================
class ReportSoftwareAPIView(APIView):
    """
    Recibe POST de un host con su lista de software instalado
    Solo crea registros de mitigación IA como 'pendiente', sin generar contenido
    """
    def post(self, request, ip):
        token = request.headers.get("Authorization", "").replace("Token ", "")
        try:
            host = Host.objects.get(ip=ip, api_token=token)
        except Host.DoesNotExist:
            return Response({"error": "Autenticación fallida"}, status=status.HTTP_403_FORBIDDEN)

        data = request.data.get("softwares", [])
        host.last_heartbeat = timezone.now()
        host.save()

        existentes = {(s.nombre.lower(), s.version): s for s in host.softwares.all()}
        recibidos = {((sw.get('DisplayName') or sw.get('nombre', 'desconocido')).lower(),
                      sw.get('DisplayVersion') or sw.get('version', 'desconocida')) for sw in data}

        ya_existentes = set(existentes.keys()) & recibidos
        nuevos = recibidos - set(existentes.keys())
        eliminados = set(existentes.keys()) - recibidos

        # Eliminar software no reportado
        for nombre, version in eliminados:
            existentes[(nombre, version)].delete()

        criticidad_map = {"CRITICAL": "critica", "HIGH": "alta", "MEDIUM": "media", "LOW": "baja", "Desconocida": "baja"}

        # Crear o actualizar software
        for sw in data:
            nombre = (sw.get('DisplayName') or sw.get('nombre', 'Desconocido')).lower()
            version = sw.get('DisplayVersion') or sw.get('version', 'Desconocida')
            if (nombre, version) in ya_existentes:
                continue

            cve_list = consultar_nvd(nombre, version)
            cve_detectado = bool(cve_list)

            highest_severity = "baja"
            for cve in cve_list:
                sev = cve.get('severity', '').upper()
                mapped = criticidad_map.get(sev, "baja")
                if mapped == "critica":
                    highest_severity = "critica"
                    break
                elif mapped == "alta" and highest_severity not in ("critica",):
                    highest_severity = "alta"
                elif mapped == "media" and highest_severity not in ("critica", "alta"):
                    highest_severity = "media"

            si = SoftwareInstalado.objects.create(
                host=host,
                nombre=nombre,
                version=version,
                cve_detectado=cve_detectado,
                criticidad=highest_severity,
                cve_info=cve_list
            )

            # SOLO CREAR REGISTROS PENDIENTES, SIN GENERAR CONTENIDO AUTOMÁTICAMENTE
            for cve in cve_list:
                MitigacionIASoftware.objects.get_or_create(
                    software=si,
                    cve_id=cve['cve_id'],
                    defaults={"estado": "pendiente"}
                )

        return Response({"status": "ok"}, status=status.HTTP_200_OK)


# ====================== API: Actualizar software ======================
class UpdateSoftwareAPIView(APIView):
    """
    Recibe POST con lista de software y actualiza el estado en la DB
    Solo crea registros de mitigación IA como 'pendiente'
    """
    def post(self, request):
        data = request.data
        ip = data.get("ip")
        softwares_recibidos = data.get("softwares", [])

        if not ip:
            return Response({"error": "IP no proporcionada"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            host = Host.objects.get(ip=ip)
        except Host.DoesNotExist:
            return Response({"error": "Host no registrado"}, status=status.HTTP_404_NOT_FOUND)

        with transaction.atomic():
            host.last_heartbeat = timezone.now()
            host.save()

            existentes = {(s.nombre.lower(), s.version): s for s in host.softwares.all()}
            nuevos_recibidos = {(s['nombre'].lower(), s['version']) for s in softwares_recibidos}

            ya_existentes = set(existentes.keys()) & nuevos_recibidos
            nuevos = nuevos_recibidos - set(existentes.keys())
            eliminados = set(existentes.keys()) - nuevos_recibidos

            criticidad_map = {"CRITICAL": "critica", "HIGH": "alta", "MEDIUM": "media", "LOW": "baja", "Desconocida": "baja"}

            # Crear nuevos
            for nombre, version in nuevos:
                si = SoftwareInstalado.objects.create(host=host, nombre=nombre, version=version)
                SoftwareCambio.objects.create(host=host, nombre=nombre, tipo_cambio='instalado', version_nueva=version)
                cves = consultar_nvd(nombre, version)
                si.cve_info = cves
                si.cve_detectado = len(cves) > 0
                si.criticidad = determinar_criticidad(cves)
                si.save()

                # SOLO CREAR REGISTROS PENDIENTES
                for cve in cves:
                    MitigacionIASoftware.objects.get_or_create(
                        software=si,
                        cve_id=cve['cve_id'],
                        defaults={"estado": "pendiente"}
                    )

            # Actualizados
            for s in softwares_recibidos:
                clave = (s['nombre'].lower(), s['version'])
                if clave in ya_existentes:
                    continue
                nombre = s['nombre'].lower()
                versiones_anteriores = [k for k in existentes.keys() if k[0] == nombre]
                if versiones_anteriores:
                    anterior_key = versiones_anteriores[0]
                    anterior_obj = existentes[anterior_key]
                    anterior_version = anterior_obj.version
                    anterior_obj.delete()

                    si = SoftwareInstalado.objects.create(host=host, nombre=nombre, version=s['version'])
                    SoftwareCambio.objects.create(
                        host=host,
                        nombre=nombre,
                        tipo_cambio='actualizado',
                        version_anterior=anterior_version,
                        version_nueva=s['version']
                    )
                    cves = consultar_nvd(nombre, s['version'])
                    si.cve_info = cves
                    si.cve_detectado = len(cves) > 0
                    si.criticidad = determinar_criticidad(cves)
                    si.save()

                    # SOLO CREAR REGISTROS PENDIENTES
                    for cve in cves:
                        MitigacionIASoftware.objects.get_or_create(
                            software=si,
                            cve_id=cve['cve_id'],
                            defaults={"estado": "pendiente"}
                        )

            # Eliminados
            for nombre, version in eliminados:
                eliminado = existentes[(nombre, version)]
                SoftwareCambio.objects.create(
                    host=host,
                    nombre=nombre,
                    tipo_cambio='desinstalado',
                    version_anterior=version
                )
                eliminado.delete()

        return Response({"status": "Actualización completa"}, status=status.HTTP_200_OK)

# ====================== API: Contadores CVE ======================
class CVECountersAPIView(APIView):
    """
    Retorna contadores de CVEs por criticidad y hosts.
    """
    def get(self, request):
        total_hosts_cve = Host.objects.filter(softwares__cve_detectado=True).distinct().count()
        cve_alta = SoftwareInstalado.objects.filter(criticidad__iexact='alta').count()
        cve_media = SoftwareInstalado.objects.filter(criticidad__iexact='media').count()
        cve_baja = SoftwareInstalado.objects.filter(criticidad__iexact='baja').count()

        return Response({
            'total_hosts_cve': total_hosts_cve,
            'cve_alta': cve_alta,
            'cve_media': cve_media,
            'cve_baja': cve_baja,
        }, status=status.HTTP_200_OK)


# ====================== API: Detalles CVE / Mitigación IA ======================
class SoftwareDetailAPIView(RetrieveAPIView):
    """
    Devuelve los detalles de un software específico, incluyendo CVEs y mitigaciones IA.
    """
    queryset = SoftwareInstalado.objects.all()
    serializer_class = SoftwareInstaladoSerializer
    lookup_field = 'id'

    def get(self, request, *args, **kwargs):
        software = self.get_object()
        serialized = self.get_serializer(software).data

        # Añadir mitigaciones IA
        mitigaciones = {}
        for m in software.mitigaciones.all():
            mitigaciones[m.cve_id] = {
                "texto": m.mitigacion_texto,
                "estado": m.estado
            }
        serialized["mitigaciones_ia"] = mitigaciones
        return Response(serialized, status=status.HTTP_200_OK)
