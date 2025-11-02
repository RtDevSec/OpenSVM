import os
import shutil
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string

from apps.hosts.models import Host
from apps.ai.models import MitigacionIASoftware  

# --- Escape de caracteres especiales para LaTeX ---
def latex_escape(text):
    if not isinstance(text, str):
        return str(text) if text else ""
    
    replacements = {
        '\\': r'\textbackslash{}',
        '~': r'\textasciitilde{}',
        '^': r'\textasciicircum{}',
        '_': r'\_',
        '&': r'\&',
        '%': r'\%',
        '$': r'\$',
        '#': r'\#',
        '{': r'\{',
        '}': r'\}',
        '<': r'\textless{}',
        '>': r'\textgreater{}',
        '´': r"'",
        '`': r"'",
        "'": r"'",
        '"': r'"',
        '“': r'"',
        '”': r'"',
        '‘': r"'",
        '’': r"'",
    }
    
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    
    # Manejar caracteres problemáticos adicionales
    text = text.replace('x27;', "'")
    
    return text

def _finalize_table(latex_lines, table_header, table_data):
    """Finaliza y añade una tabla al output LaTeX"""
    if not table_header:
        return
        
    num_cols = len(table_header)
    
    # Definir especificación de columnas simple
    col_spec = "|" + "|".join(['X'] * num_cols) + "|"
    
    latex_lines.append('\\begin{center}')
    latex_lines.append('\\begin{tblr}{')
    latex_lines.append(f'    colspec = {{{col_spec}}},')
    latex_lines.append('    row{1} = {bg=blue!10, font=\\bfseries},')
    latex_lines.append('    hlines, vlines,')
    latex_lines.append('}')
    
    # Añadir encabezado
    header_cells = ' & '.join([f'{{{latex_escape(col)}}}' for col in table_header])
    latex_lines.append(f'    {header_cells} \\\\')
    
    # Añadir datos
    for row in table_data:
        if len(row) == num_cols:
            data_cells = ' & '.join([f'{{{latex_escape(cell)}}}' for cell in row])
            latex_lines.append(f'    {data_cells} \\\\')
    
    latex_lines.append('\\end{tblr}')
    latex_lines.append('\\end{center}')
    latex_lines.append('\\vspace{0.3cm}')

# --- Conversión de Markdown a LaTeX MEJORADA ---
def markdown_to_latex(text):
    """
    Convierte texto markdown (como el generado por IA) a formato LaTeX
    Versión simplificada que mantiene el formato original
    """
    if not text:
        return ""
    
    lines = text.split('\n')
    latex_lines = []
    in_table = False
    in_list = False
    table_header = []
    table_data = []
    is_table_header_line = False
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Saltar líneas vacías
        if not line:
            if not in_table and not in_list:
                latex_lines.append('\\vspace{0.2cm}')
            continue
            
        # Encabezados ###
        if line.startswith('### '):
            if in_list:
                latex_lines.append('\\end{itemize}')
                in_list = False
            if in_table:
                _finalize_table(latex_lines, table_header, table_data)
                in_table = False
                table_header = []
                table_data = []
                
            title = line[4:].strip()
            latex_lines.append(f'\\subsection*{{{latex_escape(title)}}}')
            latex_lines.append('\\vspace{0.1cm}')
        
        # Listas con -
        elif line.startswith('- '):
            if not in_list:
                latex_lines.append('\\begin{itemize}')
                latex_lines.append('\\setlength{\\itemsep}{1pt}')
                latex_lines.append('\\setlength{\\parskip}{0pt}')
                in_list = True
            if in_table:
                _finalize_table(latex_lines, table_header, table_data)
                in_table = False
                table_header = []
                table_data = []
                
            item = line[2:].strip()
            latex_lines.append(f'  \\item {latex_escape(item)}')
        
        # Detectar inicio de tabla (línea con | y encabezados conocidos)
        elif '|' in line and any(keyword in line for keyword in ['Acción', 'Comando', 'Ámbito', 'Qué vigilar']):
            if not in_table:
                # Filtrar solo contenido real, no configuraciones LaTeX
                table_header = [cell.strip() for cell in line.split('|') 
                               if cell.strip() and not any(conf in cell for conf in ['colspec', 'row1', 'hlines', 'vlines', 'cells'])]
                if table_header:
                    in_table = True
                    is_table_header_line = True
        
        # Línea separadora de tabla (---)
        elif '---' in line and '|' in line and in_table:
            is_table_header_line = False
            continue
        
        # Filas de datos de tabla
        elif '|' in line and in_table and not is_table_header_line:
            # Filtrar configuraciones LaTeX
            cells = [cell.strip() for cell in line.split('|') 
                    if cell.strip() and not any(conf in cell for conf in ['colspec', 'row1', 'hlines', 'vlines', 'cells'])]
            if cells and not all(cell.replace('-', '').strip() == '' for cell in cells):
                table_data.append(cells)
        
        # Fin de tabla
        elif in_table and not line.startswith('|') and '---' not in line:
            _finalize_table(latex_lines, table_header, table_data)
            in_table = False
            table_header = []
            table_data = []
            
            # Procesar la línea actual como texto normal
            if line and not line.startswith('###'):
                latex_lines.append(latex_escape(line))
                latex_lines.append('\\vspace{0.1cm}')
        
        # Texto normal (solo si no estamos en una tabla)
        elif not in_table and line and not line.startswith('###') and not line.startswith('- '):
            if in_list:
                latex_lines.append('\\end{itemize}')
                in_list = False
                
            # Solo añadir texto si no es una configuración de tabla
            if not any(conf in line for conf in ['colspec', 'row1', 'hlines', 'vlines', 'cells']):
                latex_lines.append(latex_escape(line))
                latex_lines.append('\\vspace{0.1cm}')
    
    # Cerrar elementos abiertos al final
    if in_table:
        _finalize_table(latex_lines, table_header, table_data)
    if in_list:
        latex_lines.append('\\end{itemize}')
    
    return '\n'.join(latex_lines)

# Función para calcular métricas IA
def calcular_metricas_ia(hosts_data):
    total_cves = 0
    total_cves_mitigadas_ia = 0
    
    # Recorrer todos los hosts y software
    for host in hosts_data:
        for software in host.get('softwares', []):
            for cve in (software.cve_info or []):
                total_cves += 1
                # Verificar si tiene mitigación IA
                if cve.get('mitigacion_texto'):
                    total_cves_mitigadas_ia += 1
    
    # Calcular métricas
    total_cves_pendientes = total_cves - total_cves_mitigadas_ia
    porcentaje_mitigacion_ia = (total_cves_mitigadas_ia / total_cves * 100) if total_cves > 0 else 0
    
    return {
        'total_cves': total_cves,
        'total_cves_mitigadas_ia': total_cves_mitigadas_ia,
        'total_cves_pendientes': total_cves_pendientes,
        'porcentaje_mitigacion_ia': porcentaje_mitigacion_ia
    }

# Funcion Para generar informe
def generar_informe_hosts(request=None):
    temp_dir = os.path.join(settings.MEDIA_ROOT, "temp_latex")
    os.makedirs(temp_dir, exist_ok=True)

    try:
        hosts = Host.objects.prefetch_related("softwares").all()
        hosts_data = []

        for h in hosts:
            softwares = [s for s in h.softwares.all() if s.criticidad.lower() in ("media", "alta", "critica")]

            for s in softwares:
                registros = MitigacionIASoftware.objects.filter(software=s)
                # ✅ CAMBIO: Usar markdown_to_latex en lugar de replace simple
                mitig_dict = {r.cve_id: markdown_to_latex(r.mitigacion_texto or "") for r in registros}

                # cve_info ya es lista de dicts: aseguramos que tenga 'mitigacion_texto'
                cve_info_con_mitigacion = []
                for cve in getattr(s, "cve_info", []):
                    cve_info_con_mitigacion.append({
                        "cve_id": latex_escape(cve.get("cve_id")),
                        "description": latex_escape(cve.get("description")),
                        "mitigacion_texto": mitig_dict.get(cve.get("cve_id"), "") if mitig_dict.get(cve.get("cve_id")) else None
                    })

                s.cve_info = cve_info_con_mitigacion

            hosts_data.append({
                "host": h,  
                "hostname_escaped": latex_escape(h.hostname),
                "ip_escaped": latex_escape(h.ip),
                "softwares": softwares,
                "version": latex_escape(h.sistema_operativo)
            })

        hosts_vulnerables = [h for h in hosts_data if h["softwares"]]
        hosts_no_vulnerables = [h for h in hosts_data if not h["softwares"]]

        total_hosts = hosts.count()
        so_counter = Counter([h.sistema_operativo for h in hosts])
        so_metrics = list(so_counter.items())
        total_softwares = sum(len(h["host"].softwares.all()) for h in hosts_data)
        total_vulnerabilidades = sum(len(s.cve_info or []) for h in hosts_data for s in h["softwares"])

        vuln_por_criticidad_dict = {"baja": 0, "media": 0, "alta": 0, "critica": 0}
        for h in hosts_data:
            for s in h["softwares"]:
                nivel = s.criticidad.lower()
                if nivel in vuln_por_criticidad_dict:
                    vuln_por_criticidad_dict[nivel] += 1
        vuln_por_criticidad = [(c.capitalize(), count) for c, count in vuln_por_criticidad_dict.items()]

        hosts_por_so = defaultdict(list)
        for h in hosts_data:
            hosts_por_so[h["host"].sistema_operativo].append(h)

        so_dashboards = []
        for so, hs in hosts_por_so.items():
            vulnerables = [h for h in hs if h["softwares"]]
            so_dashboards.append({
                "so": so,
                "total_hosts": len(hs),
                "vulnerables": len(vulnerables),
                "hosts_vulnerables": vulnerables,
                "hosts_no_vulnerables": [h for h in hs if not h["softwares"]],
            })

        # Calcular métricas IA
        metricas_ia = calcular_metricas_ia(hosts_data)

        context = {
            "hosts": hosts,
            "hosts_data": hosts_data,
            "total_hosts": total_hosts,
            "so_metrics": so_metrics,
            "hosts_vulnerables": hosts_vulnerables,
            "hosts_no_vulnerables": hosts_no_vulnerables,
            "so_dashboards": so_dashboards,
            "total_softwares": total_softwares,
            "total_vulnerabilidades": total_vulnerabilidades,
            "vuln_por_criticidad": vuln_por_criticidad,
            "porcentaje_vulnerables": (len(hosts_vulnerables)/total_hosts*100) if total_hosts else 0,
            "porcentaje_no_vulnerables": (len(hosts_no_vulnerables)/total_hosts*100) if total_hosts else 0,
            
            # ✅ AÑADIR: Métricas IA al contexto
            "total_cves": metricas_ia['total_cves'],
            "total_cves_mitigadas_ia": metricas_ia['total_cves_mitigadas_ia'],
            "total_cves_pendientes": metricas_ia['total_cves_pendientes'],
            "porcentaje_mitigacion_ia": metricas_ia['porcentaje_mitigacion_ia'],
        }

        # ========================= TEMPLATES LATEX =========================
        latex_templates_dir = "/app/apps/informes/templates/latex/informe_analisis"
        archivos_tex = {
            "portada.tex": "portada.tex",
            "styles.tex": "styles.tex",
            "main_auditorias.tex": "main_auditorias.tex",
            "metricas_hosts.tex": "metricas_hosts.tex",
        }
        if hosts.exists():
            archivos_tex["informe_hosts.tex"] = "informe_hosts.tex"
        if hosts_vulnerables:
            archivos_tex["informe_vulnerabilidades_software.tex"] = "informe_vulnerabilidades_software.tex"

        for archivo, template_file in archivos_tex.items():
            contenido = render_to_string(os.path.join(latex_templates_dir, template_file), context)
            with open(os.path.join(temp_dir, archivo), "w", encoding="utf-8") as f:
                f.write(contenido)

        # Copiar .sty
        for sty_file in os.listdir(latex_templates_dir):
            if sty_file.endswith(".sty"):
                shutil.copy(
                    os.path.join(latex_templates_dir, sty_file),
                    os.path.join(temp_dir, sty_file)
                )

        # Copiar imágenes
        for img_name in ["OpenSVM_Logo.png", "main_back_opaco.png"]:
            img_src = os.path.join(latex_templates_dir, img_name)
            if os.path.exists(img_src):
                shutil.copy(img_src, os.path.join(temp_dir, img_name))

        # ========================= COMPILAR PDF =========================
        original_dir = os.getcwd()
        os.chdir(temp_dir)
        try:
            # Primera compilación
            result1 = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "main_auditorias.tex"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120
            )
            # Segunda compilación para referencias cruzadas
            result2 = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "main_auditorias.tex"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120
            )
        finally:
            os.chdir(original_dir)

        pdf_path = os.path.join(temp_dir, "main_auditorias.pdf")
        if not os.path.exists(pdf_path):
            error_msg = (
                f"Error en compilación LaTeX (código {result2.returncode}):\n"
                f"STDOUT: {result2.stdout}\nSTDERR: {result2.stderr}"
            )
            error_log_path = os.path.join(temp_dir, "latex_error.log")
            with open(error_log_path, "w", encoding="utf-8") as f:
                f.write(error_msg)
            return HttpResponse(f"Error al compilar LaTeX. Revisa {error_log_path}", status=500)

        with open(pdf_path, "rb") as f:
            pdf_data = f.read()
        
        # ✅ CAMBIO: Generar nombre del archivo con fecha actual
        fecha_actual = datetime.now().strftime("%d_%m_%Y")
        nombre_archivo = f"OpenSVM_Report_{fecha_actual}.pdf"
        
        response = HttpResponse(pdf_data, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{nombre_archivo}"'
        return response

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)