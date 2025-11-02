from django.http import HttpResponse
from .latex import generar_informe_hosts

def informe_hosts_view(request):
    return generar_informe_hosts()
