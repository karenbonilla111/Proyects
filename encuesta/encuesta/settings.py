"""
Django settings for encuesta project.

Minimal configuration: no admin, no auth, solo mensajes y tu app encuesta.
"""

from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY
SECRET_KEY = 'django-insecure-jjkfs(kfz_66dzt*!49nna$)pl5vxs#unpu9u1lwy8!0+si_a_'
DEBUG = True
ALLOWED_HOSTS = []

# Application definition
INSTALLED_APPS = [
    'django.contrib.sessions',      # ya existe en la BD
    'django.contrib.messages',      # para mensajes
    'django.contrib.staticfiles',
    'encuesta',                     # tu app propia
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',  # necesario para mensajes
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'encuesta.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],  # puedes agregar rutas globales a templates si quieres
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.messages.context_processors.messages',  # necesario para mensajes
            ],
        },
    },
]

WSGI_APPLICATION = 'encuesta.wsgi.application'

# Database
DATABASES = {
    "default": {
        "ENGINE": "mssql",
        "NAME": "Desarrollo",
        "ATOMIC_REQUESTS": False,
        "HOST": "172.16.36.6",
        "USER": "userdes",
        "PASSWORD": "D@wUQwKb4",
        "OPTIONS": {
            "isolation_level": "READ UNCOMMITTED",
            "trusted_connection": "yes",
        },
    }
}

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
# STATICFILES_DIRS = [BASE_DIR / "static"]

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Messages settings (opcional, para usar bootstrap o clases CSS)
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG: 'debug',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'error',
}
