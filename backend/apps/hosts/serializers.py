from rest_framework import serializers
from .models import Host, SoftwareInstalado, Notification
from rest_framework.exceptions import ValidationError

# Serializer para el modelo SoftwareInstalado
class SoftwareInstaladoSerializer(serializers.ModelSerializer):
    descripcion = serializers.SerializerMethodField()

    class Meta:
        model = SoftwareInstalado
        fields = [
            'id',
            'nombre',
            'version',
            'criticidad',
            'cve_detectado',
            'descripcion',  # Resumen de CVEs
            'cve_info',     # Lista completa de CVEs con título y descripción
        ]

    def get_descripcion(self, obj):
        """
        Genera una descripción resumida de los CVEs asociados al software.
        """
        if not obj.cve_info:
            return ""
        return ", ".join([cve.get('description', '') or cve.get('descripcion', '') for cve in obj.cve_info])


# Serializer para el modelo Host
# Convierte cada objeto Host a JSON y anida los softwares asociados
class HostSerializer(serializers.ModelSerializer):
    softwares = SoftwareInstaladoSerializer(many=True, read_only=True)

    class Meta:
        model = Host
        fields = [
            'id',
            'hostname',
            'ip',
            'sistema_operativo',
            'serial_number',
            'mac_address',
            'is_online',
            'softwares',
        ]

    def validate(self, data):
        ip = data.get('ip')
        mac = data.get('mac_address') or None
        serial = data.get('serial_number') or None

        host_id = self.instance.id if self.instance else None  # ID del host actual si existe

        if ip and Host.objects.exclude(id=host_id).filter(ip=ip).exists():
            raise ValidationError({'IP Duplicate': 'Ya existe un host con esta IP.'})

        if mac and Host.objects.exclude(id=host_id).filter(mac_address=mac).exists():
            raise ValidationError({'MAC Duplicate': 'Ya existe un host con esta MAC.'})

        if serial and Host.objects.exclude(id=host_id).filter(serial_number=serial).exists():
            raise ValidationError({'S/N Duplicate': 'Ya existe un host con este serial.'})

        return data


# Serializador de notificaciones de host

class NotificationSerializer(serializers.ModelSerializer):
    host_name = serializers.CharField(source='host.hostname', default='General', read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'host', 'host_name', 'message', 'level', 'timestamp', 'read']