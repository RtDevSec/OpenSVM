from rest_framework import serializers
from .models import Event

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ['id', 'name', 'start', 'end', 'details', 'color']
    
    def validate_start(self, value):
        # Permitir null
        return value
    
    def validate_end(self, value):
        # Permitir null  
        return value