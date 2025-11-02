FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# Instalar LaTeX mínimo para pdflatex
RUN apt-get update && apt-get install -y --no-install-recommends \
    texlive-latex-base \
    texlive-fonts-recommended \
    texlive-lang-spanish \
    texlive-latex-extra \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copiar requirements y los instalamos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la app
COPY . .

EXPOSE 8000
CMD ["gunicorn", "svm_open.wsgi:application", "--bind", "0.0.0.0:8000"]
