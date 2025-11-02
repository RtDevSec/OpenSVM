import requests
import time
import random
from django.conf import settings
from django.utils import timezone

# Cache simple en memoria (puede reemplazarse por Redis)
NVD_CACHE = {}  # {(nombre.lower(), version): (timestamp, cve_list)}

NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"
CACHE_TTL_SECONDS = 24 * 3600  # 24h

def consultar_nvd(nombre_software, version, retries=3):
    key = (nombre_software.lower(), version)
    now = timezone.now().timestamp()

    # Usar cache si existe y está vigente
    if key in NVD_CACHE:
        timestamp, cve_list = NVD_CACHE[key]
        if now - timestamp < CACHE_TTL_SECONDS:
            return cve_list

    api_key = getattr(settings, "NVD_API_KEY", None)
    if not api_key:
        print("WARNING: No NVD API key found in settings.")
        return []

    query = f"{nombre_software} {version}"
    headers = {
        "apiKey": api_key,
        "User-Agent": "MySVMApp/1.0"
    }
    params = {
        "keywordSearch": query,
        "resultsPerPage": 5
    }

    for attempt in range(retries):
        try:
            resp = requests.get(NVD_API_URL, headers=headers, params=params, timeout=10)
            if resp.status_code == 429:
                # Too Many Requests: esperar y reintentar
                wait = (2 ** attempt) + random.random()
                print(f"NVD 429 detected, retrying in {wait:.1f}s...")
                time.sleep(wait)
                continue
            resp.raise_for_status()
            data = resp.json()
            cve_items = data.get('vulnerabilities', [])

            cve_list = []
            for item in cve_items:
                cve_id = item.get('cve', {}).get('id', 'N/A')
                desc_data = item.get('cve', {}).get('descriptions', [])
                description = next((d['value'] for d in desc_data if d['lang'] == 'en'), 'Sin descripción')

                severity = "Desconocida"
                metrics = item.get('cve', {}).get('metrics', {})
                if "cvssMetricV31" in metrics:
                    severity = metrics["cvssMetricV31"][0].get('cvssData', {}).get('baseSeverity', severity)
                elif "cvssMetricV30" in metrics:
                    severity = metrics["cvssMetricV30"][0].get('cvssData', {}).get('baseSeverity', severity)

                cve_list.append({
                    "cve_id": cve_id,
                    "description": description,
                    "severity": severity,
                })

            # Guardar en cache
            NVD_CACHE[key] = (now, cve_list)
            return cve_list

        except requests.RequestException as e:
            print(f"Error consultando NVD: {e}")
            wait = (2 ** attempt) + random.random()
            time.sleep(wait)

    # Si fallan todos los intentos
    print(f"Fallo consultando NVD para {nombre_software} {version}, retornando lista vacía")
    return []
