from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q

from apps.hosts.models import SoftwareInstalado
from .models import MitigacionIASoftware
from .utils import generar_mitigacion_ia


class GenerarMitigacionIAAPIView(APIView):
    """
    API para generar mitigación IA bajo demanda con caché
    """
    def post(self, request, software_id, cve_id):
        try:
            software = SoftwareInstalado.objects.get(id=software_id)

            mitigacion, created = MitigacionIASoftware.objects.get_or_create(
                software=software,
                cve_id=cve_id,
                defaults={"estado": "en_proceso"}
            )

            # ✅ Si YA está generada, devolver la cache
            if not created and mitigacion.estado == "completado" and mitigacion.mitigacion_texto:
                return Response({
                    "estado": "completado",
                    "mitigacion": mitigacion.mitigacion_texto,
                    "cached": True
                }, status=status.HTTP_200_OK)

            # Si existía pero estaba pendiente/failed → regenerar
            if not created and mitigacion.estado in ["pendiente", "failed"]:
                mitigacion.estado = "en_proceso"
                mitigacion.save()

            # CVE lookup
            cve_info = next((c for c in software.cve_info if c['cve_id'] == cve_id), None)
            if not cve_info:
                mitigacion.estado = "failed"
                mitigacion.save()
                return Response({"error": "CVE no encontrado"}, status=status.HTTP_404_NOT_FOUND)

            # Llamar IA
            text = generar_mitigacion_ia(
                cve_id=cve_id,
                descripcion=cve_info.get("description", ""),
                software=software.nombre,
                criticidad=software.criticidad
            )

            mitigacion.mitigacion_texto = text
            mitigacion.estado = "completado"
            mitigacion.save()

            return Response({
                "estado": "completado",
                "mitigacion": text,
                "cached": False
            })

        except SoftwareInstalado.DoesNotExist:
            return Response({"error": "Software no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class EstadosMitigacionAPIView(APIView):
    """
    API para obtener estados de mitigación IA para múltiples softwares
    """
    def get(self, request):
        try:
            # Obtener todos los softwares con sus CVEs
            softwares = SoftwareInstalado.objects.prefetch_related('mitigaciones').all()
            
            estados = {}
            
            for software in softwares:
                if not software.cve_info:
                    continue
                    
                software_estados = {}
                
                for cve in software.cve_info:
                    cve_id = cve.get('cve_id')
                    if not cve_id:
                        continue
                    
                    # Buscar mitigación existente
                    mitigacion = software.mitigaciones.filter(cve_id=cve_id).first()
                    
                    if mitigacion:
                        if mitigacion.estado == "completado":
                            software_estados[cve_id] = "Generada"
                        elif mitigacion.estado == "en_proceso":
                            software_estados[cve_id] = "Pendiente"
                        else:
                            software_estados[cve_id] = "No Generada"
                    else:
                        software_estados[cve_id] = "No Generada"
                
                if software_estados:
                    estados[str(software.id)] = software_estados
            
            return Response(estados)
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)