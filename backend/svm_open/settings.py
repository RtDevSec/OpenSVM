import os
from pathlib import Path
from dotenv import load_dotenv

# -----------------------------
# Internacionalización
# -----------------------------
LANGUAGE_CODE = 'es-es'   # Idioma español (España)
TIME_ZONE = 'Europe/Madrid'  # Zona horaria de España
USE_I18N = True
USE_TZ = True


# -----------------------------
# Carga de variables de entorno
# -----------------------------
load_dotenv()  # lee el archivo .env en la raíz del proyecto

# -----------------------------
# Paths base
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# -----------------------------
# Seguridad
# -----------------------------
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'change-me')  # Cambiar en producción
DEBUG = os.getenv('DJANGO_DEBUG', 'True') == 'True'       # DEBUG desde .env
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')

# -----------------------------
# Aplicaciones instaladas
# -----------------------------
INSTALLED_APPS = [
    # Django core
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Librerías externas
    'rest_framework',   # Django REST Framework: APIs REST
    'corsheaders',      # django-cors-headers: manejo de CORS

    # Apps internas
    'apps.user', # App Usuario
    'apps.hosts',       # Gestión de hosts y vulnerabilidades
    'apps.weather', # App tiempo
    'apps.events', # App Calendario
    'apps.informes', # Generar informes en latex
    'apps.ai' # Modulo Integral de IA
]

# -----------------------------
# Middleware
# -----------------------------
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',          # Debe ir antes de CommonMiddleware
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'svm_open.urls'

# -----------------------------
# Templates
# -----------------------------
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],          # Carpeta para templates globales si es necesario
        'APP_DIRS': True,    # Busca templates dentro de cada app
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'svm_open.wsgi.application'

# -----------------------------
# Base de datos
# -----------------------------

DATABASES = {
    'default': {
        'ENGINE': os.environ.get('DB_ENGINE'),
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': int(os.environ.get('DB_PORT', 5432)),
    }
}
# -----------------------------
# Validación de contraseñas
# -----------------------------
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',},
]

# ======================== NIST NVD API REST KEY ========================
# 
NVD_API_KEY = os.environ.get('NVD_API_KEY')

# ======================== GEMINI_API_KEY ========================

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

# ======================== WHEATHER API KEY ========================
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY')


# -----------------------------
# Archivos estáticos
# -----------------------------
STATIC_URL = 'static/'

# -----------------------------
# Clave primaria por defecto
# -----------------------------
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# -----------------------------
# Configuración de CORS
# -----------------------------
CORS_ALLOW_ALL_ORIGINS = os.environ.get('CORS_ALLOW_ALL_ORIGINS', 'False') == 'True'
CORS_ALLOW_CREDENTIALS = os.environ.get('CORS_ALLOW_CREDENTIALS', 'True') == 'True'

# Si CORS_ALLOW_ALL_ORIGINS es True, ignora CORS_ALLOWED_ORIGINS
if CORS_ALLOW_ALL_ORIGINS:
    CORS_ALLOWED_ORIGINS = []  # No es necesario cuando allow_all es True


# Para producción, se recomienda:
# CORS_ALLOWED_ORIGINS = [
#     "https://midominio.com",
# ]

# RUTA DE /MEDIA PARA GENERE PDFs temporales
MEDIA_ROOT = os.path.join(BASE_DIR, "media")
MEDIA_URL = "/media/"
