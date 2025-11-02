# apps/ai/utils.py

from google import genai
from django.conf import settings
from .models import MitigacionIASoftware

# Inicializar cliente una vez
client = genai.Client(api_key=settings.GEMINI_API_KEY)

# Modelos de fallback (gratis, Text-out)
MODELOS = [
    "gemini-2.5-flash-lite",  # Más rápido y suficiente para texto técnico
    "gemini-2.0-flash-lite",  # Segundo más rápido
    "gemini-2.5-flash",       # Más lento pero mejor calidad
    "gemini-2.0-flash",       # Último fallback
]

# =====================================================================
# ✅ MITIGACIÓN BLUE TEAM — FORMATO SOC (DEFAULT) CON FALLBACK
# =====================================================================
def generar_mitigacion_ia(cve_id, descripcion, software, criticidad=None):
    prompt = f"""
Actúa como analista Blue Team Senior. 
Devuelve mitigación estilo SOC: directa, operativa, sin adornos.

Datos:
- CVE: {cve_id}
- Software: {software}
- Descripción: {descripcion or "No disponible"}
- Criticidad interna: {criticidad or "No indicada"}

Formato de salida obligatorio:

### Resumen
[Breve descripción del riesgo real]

### Impacto
- [Impacto 1]
- [Impacto 2]
- [Impacto 3]

### Acciones inmediatas
| Acción | Comando / Procedimiento |
|---|---|
| [Acción] | [Paso/Comando] |
| [Acción] | [Paso/Comando] |
| [Acción] | [Paso/Comando] |

### Controles compensatorios
- [Control 1]
- [Control 2]
- [Control 3]

### Monitoreo & Detección
| Ámbito | Qué vigilar |
|---|---|
| Logs | [...] |
| FIM | [...] |
| EDR | [...] |
| Query | [...] |

### Riesgo si no se mitiga
[Descripción clara del impacto]
"""
    
    # Intentar con cada modelo hasta que uno funcione
    for modelo in MODELOS:
        try:
            print(f"🔧 Intentando con modelo: {modelo}")
            response = client.models.generate_content(
                model=modelo,
                contents=prompt
            )
            print(f"✅ Éxito con modelo: {modelo}")
            return response.text.strip()
            
        except Exception as e:
            print(f"❌ Falló modelo {modelo}: {str(e)}")
            continue  # Intentar con el siguiente modelo
    
    # Si todos los modelos fallan
    error_msg = f"⚠️ Todos los modelos fallaron para CVE {cve_id}"
    print(error_msg)
    return error_msg


# =====================================================================
# ✅ CVSS + ANÁLISIS CONSULTOR CON FALLBACK
# =====================================================================
def generar_cvss_analisis(vuln, sistema, av, pr, ui, scope, c, i, a):
    prompt = f"""
Actúa como experto CVE/CVSS.
Genera vector CVSS y análisis consultivo resumido.

INPUT:
- Vulnerabilidad: {vuln}
- Sistema: {sistema}
- AV: {av}
- PR: {pr}
- UI: {ui}
- Scope: {scope}
- C:{c} I:{i} A:{a}

Salida:
1) Vector CVSS v3.1
2) Score y severidad
3) Justificación breve por métrica
4) Riesgo negocio
5) Mitigaciones priorizadas
6) Controles compensatorios
7) Riesgo residual
"""

    # Intentar con cada modelo hasta que uno funcione
    for modelo in MODELOS:
        try:
            print(f"🔧 Intentando CVSS con modelo: {modelo}")
            response = client.models.generate_content(
                model=modelo,
                contents=prompt
            )
            print(f"✅ Éxito CVSS con modelo: {modelo}")
            return response.text.strip()
            
        except Exception as e:
            print(f"❌ Falló modelo {modelo} para CVSS: {str(e)}")
            continue
    
    # Si todos los modelos fallan
    error_msg = f"⚠️ Todos los modelos fallaron para análisis CVSS"
    print(error_msg)
    return error_msg


# =====================================================================
# ✅ GENERAR Y GUARDAR MITIGACIÓN EN LA DB (SIN CELERY)
# =====================================================================
def generar_y_guardar_mitigacion(mitigacion: MitigacionIASoftware):

    # ✅ Si ya existe y está completa, devolver sin procesar nada
    if mitigacion.estado == "completado" and mitigacion.mitigacion_texto:
        print(f"✅ Mitigación cache: {mitigacion.cve_id}")
        return mitigacion.mitigacion_texto

    print(f"🚀 Generando mitigación IA para {mitigacion.cve_id}...")

    software = mitigacion.software
    cve_info = next((c for c in software.cve_info if c['cve_id'] == mitigacion.cve_id), {})
    descripcion = cve_info.get('description', '')

    # ✅ marcar en proceso (solo si no estaba lista)
    mitigacion.estado = "en_proceso"
    mitigacion.save()

    try:
        mitigacion_texto = generar_mitigacion_ia(
            cve_id=mitigacion.cve_id,
            descripcion=descripcion,
            software=software.nombre,
            criticidad=software.criticidad
        )

        # ✅ guardar resultado
        mitigacion.mitigacion_texto = mitigacion_texto
        mitigacion.estado = "completado"
        mitigacion.save()

        print(f"✅ Mitigación generada y guardada {mitigacion.cve_id}")
        return mitigacion_texto
    
    except Exception as e:
        print(f"❌ Error generando mitigación {mitigacion.cve_id}: {str(e)}")
        mitigacion.estado = "failed"
        mitigacion.save()
        return None
