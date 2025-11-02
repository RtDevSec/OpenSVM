from django.urls import path
from django.http import HttpResponse
from django.views.decorators.cache import never_cache
from .models import Host
import os, sys, tempfile, zipfile, subprocess
from io import BytesIO
from apps.user.models import User

# Utilidad para headers anti-cache
def add_never_cache_headers(response):
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'


def get_server_ip():
    """Obtiene la IP del servidor desde el primer usuario disponible."""
    user = User.objects.first()
    if not user or not user.server_ip:
        return None
    return user.server_ip


# =================== AGENTE WINDOWS =====================
@never_cache
def descargar_agente_windows(request, host_id):
    try:
        host = Host.objects.get(id=host_id)
    except Host.DoesNotExist:
        return HttpResponse("Host no encontrado", status=404)

    server_ip = get_server_ip()
    if not server_ip:
        return HttpResponse("IP Server no configurada. Revise ajustes de usuario.", status=400)

    ip = host.ip
    scheme = 'https' if request.is_secure() else 'http'
    server_url = f"{scheme}://{server_ip}:8000/api/reportar_software/{ip}/"
    api_token_safe = str(host.api_token or "")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(base_dir, "agent_templates", "template_windows_agent.py.txt")

    with tempfile.TemporaryDirectory() as tmpdir:
        agente_py = os.path.join(tmpdir, f"agente_windows_{ip}.py")
        dist_dir = os.path.join(tmpdir, "dist")
        exe_path = os.path.join(dist_dir, f"agente_windows_{ip}.exe")

        # Leer y reemplazar template
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
        script_code = template_content.replace("{{SERVER_URL}}", server_url).replace("{{API_TOKEN}}", api_token_safe)
        with open(agente_py, "w", encoding="utf-8") as f:
            f.write(script_code)

        # Intentar generar .exe si estamos en Windows
        if sys.platform == "win32":
            try:
                subprocess.run(
                    [sys.executable, "-m", "PyInstaller", "--onefile", "--distpath", dist_dir, agente_py],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                if os.path.isfile(exe_path):
                    with open(exe_path, "rb") as f:
                        exe_data = f.read()
                    zip_buffer = BytesIO()
                    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                        zip_file.writestr(f"agente_windows_{ip}.exe", exe_data)
                    zip_buffer.seek(0)
                    response = HttpResponse(zip_buffer, content_type="application/zip")
                    response["Content-Disposition"] = f"attachment; filename=agente_windows_{ip}.zip"
                    add_never_cache_headers(response)
                    return response
            except subprocess.CalledProcessError:
                pass

        # Fallback: devolver script .py en ZIP
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.write(agente_py, arcname=f"agente_windows_{ip}.py")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type="application/zip")
        response["Content-Disposition"] = f"attachment; filename=agente_windows_{ip}.zip"
        add_never_cache_headers(response)
        return response


# =================== AGENTE LINUX =====================
@never_cache
def descargar_agente_linux(request, host_id):
    try:
        host = Host.objects.get(id=host_id)
    except Host.DoesNotExist:
        return HttpResponse("Host no encontrado", status=404)

    server_ip = get_server_ip()
    if not server_ip:
        return HttpResponse("IP Server no configurada. Revise ajustes de usuario.", status=400)

    ip = host.ip
    scheme = 'https' if request.is_secure() else 'http'
    server_url = f"{scheme}://{server_ip}:8000/api/reportar_software/{ip}/"
    api_token_safe = str(host.api_token or "")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(base_dir, "agent_templates", "template_linux_agent.py.txt")

    with tempfile.TemporaryDirectory() as tmpdir:
        agente_py = os.path.join(tmpdir, f"agente_linux_{ip}.py")

        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
        script_code = template_content.replace("{{SERVER_URL}}", server_url).replace("{{API_TOKEN}}", api_token_safe)
        with open(agente_py, "w", encoding="utf-8") as f:
            f.write(script_code)

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.write(agente_py, arcname=f"agente_linux_{ip}.py")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type="application/zip")
        response["Content-Disposition"] = f"attachment; filename=agente_linux_{ip}.zip"
        add_never_cache_headers(response)
        return response


# =================== AGENTE MAC =====================
@never_cache
def descargar_agente_mac(request, host_id):
    try:
        host = Host.objects.get(id=host_id)
    except Host.DoesNotExist:
        return HttpResponse("Host no encontrado", status=404)

    server_ip = get_server_ip()
    if not server_ip:
        return HttpResponse("IP Server no configurada. Revise ajustes de usuario.", status=400)

    ip = host.ip
    scheme = 'https' if request.is_secure() else 'http'
    server_url = f"{scheme}://{server_ip}:8000/api/reportar_software/{ip}/"
    api_token_safe = str(host.api_token or "")

    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(base_dir, "agent_templates", "template_mac_agent.py.txt")

    with tempfile.TemporaryDirectory() as tmpdir:
        agente_py = os.path.join(tmpdir, f"agente_mac_{ip}.py")

        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
        script_code = template_content.replace("{{SERVER_URL}}", server_url).replace("{{API_TOKEN}}", api_token_safe)
        with open(agente_py, "w", encoding="utf-8") as f:
            f.write(script_code)

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.write(agente_py, arcname=f"agente_mac_{ip}.py")
        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type="application/zip")
        response["Content-Disposition"] = f"attachment; filename=agente_mac_{ip}.zip"
        add_never_cache_headers(response)
        return response



def error_agente(mensaje, status=400):
    response = HttpResponse(mensaje, status=status)
    add_never_cache_headers(response)
    return response
