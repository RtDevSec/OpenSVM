# views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import User
from .serializers import UserSerializer

# Obtener o crear usuario
@api_view(['GET', 'POST'])
def get_or_create_user(request):
    if request.method == 'GET':
        # GET: Obtener usuario existente
        user = User.objects.first()
        if user:
            serializer = UserSerializer(user)
            return Response(serializer.data)
        return Response({'detail': 'No user found'}, status=status.HTTP_404_NOT_FOUND)
    
    elif request.method == 'POST':
        # POST: Crear nuevo usuario
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Actualizar usuario
@api_view(['PUT', 'PATCH'])
def update_user(request, user_id):
    try:
        user = User.objects.get(pk=user_id)
        
        # Para PATCH, permitir actualización parcial
        partial = request.method == 'PATCH'
        serializer = UserSerializer(user, data=request.data, partial=partial)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except User.DoesNotExist:
        return Response({'error': 'Usuario no encontrado'}, status=status.HTTP_404_NOT_FOUND)