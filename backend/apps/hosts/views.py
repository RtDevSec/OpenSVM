from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response
from .models import Host, SoftwareInstalado
from .serializers import HostSerializer
from django.shortcuts import get_object_or_404
from .models import Notification
from .serializers import NotificationSerializer

# Vista de solo lectura para listar hosts
# ListAPIView ya implementa GET /api/hosts/
class HostListAPIView(generics.ListAPIView):
    # Queryset: todos los hosts en la base de datos
    queryset = Host.objects.all()
    # Serializer que convierte los objetos a JSON
    serializer_class = HostSerializer


# POST: Crear Host
class HostCreateAPIView(generics.CreateAPIView):
    queryset = Host.objects.all()
    serializer_class = HostSerializer

# POST: Modificar Hosts

class HostUpdateAPIView(generics.UpdateAPIView):
    queryset = Host.objects.all()
    serializer_class = HostSerializer
    lookup_field = 'pk'  # buscar por id    

# POST: Eliminar Hosts
class HostDeleteAPIView(APIView):
    def delete(self, request, pk, format=None):
        host = get_object_or_404(Host, pk=pk)
        host.delete()
        return Response({"detail": "Host eliminado"}, status=status.HTTP_200_OK)
    

# POST NOTIFICACIONES:

class PublicNotificationListAPIView(generics.ListCreateAPIView):
    queryset = Notification.objects.all().order_by('-timestamp')
    serializer_class = NotificationSerializer
    permission_classes = []  # sin autenticación


class ToggleNotificationReadAPIView(APIView):
    """
    Marca una notificación como leída o no leída según su estado actual
    """
    def post(self, request, pk, format=None):
        notification = get_object_or_404(Notification, pk=pk)
        notification.read = not notification.read
        notification.save()
        return Response({
            "id": notification.id,
            "read": notification.read,
            "status": "toggled"
        }, status=status.HTTP_200_OK)