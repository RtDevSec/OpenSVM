# serializers.py
from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'nombre', 'apellido', 'telefono', 'correo_electronico', 'localidad', 'server_ip', 'imagen_perfil']
        extra_kwargs = {
            'server_ip': {'required': False, 'allow_null': True},
            'imagen_perfil': {'required': False, 'allow_null': True},
        }
    
    def validate_localidad(self, value):
        """Validación personalizada para localidad"""
        if value and len(value) > 100:
            raise serializers.ValidationError("La localidad no puede tener más de 100 caracteres")
        return value

    def update(self, instance, validated_data):
        """Manejar actualización manteniendo la imagen existente si no se proporciona una nueva"""
        # Si no se proporciona una nueva imagen, mantener la existente
        if 'imagen_perfil' not in validated_data:
            validated_data['imagen_perfil'] = instance.imagen_perfil
        
        return super().update(instance, validated_data)