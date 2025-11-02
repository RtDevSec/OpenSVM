FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    texlive-latex-base \
    texlive-fonts-recommended \
    texlive-lang-spanish \
    texlive-latex-extra \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no root
RUN useradd -m appuser
USER appuser

WORKDIR /app

# Crear entorno virtual y añadirlo al PATH
RUN python -m venv /home/appuser/venv
ENV PATH="/home/appuser/venv/bin:$PATH"

# Copiar requirements e instalar paquetes en el venv
COPY --chown=appuser:appuser requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY --chown=appuser:appuser . .

EXPOSE 8000

# Ejecutar Gunicorn en lugar de runserver
CMD ["gunicorn", "svm_open.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "120"]