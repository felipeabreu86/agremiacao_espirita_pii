import os

from pathlib import Path

from aepedroii.utils.env_loader import loader

# Variáveis básicas de configuração e variáveis de ambiente

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = loader.get_env("SECRET_KEY")
DEBUG = loader.get_env("DEBUG", "False", convert_to_bool=True)
ALLOWED_HOSTS = loader.env_list("ALLOWED_HOSTS")


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

INSTALLED_APPS += [
    "aepedroii.apps.home",
    "aepedroii.apps.usuarios",
    "aepedroii.apps.avisos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "aepedroii.setup.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "aepedroii.setup.wsgi.application"


# Configuração de Logging

# Criar diretório de logs se não existir
LOG_DIR = BASE_DIR.parent.parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "debug.log"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": str(LOG_FILE),
            "mode": "a",  # Append mode
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file"],
            "level": "INFO",
        },
        "django.core.mail": {
            "handlers": ["console", "file"],
            "level": "DEBUG",
        },
    },
}


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# Cache

if DEBUG:
    # DESENVOLVIMENTO - Local Memory
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "aepedroii-cache",
            "TIMEOUT": 300,  # 5 minutos
            "OPTIONS": {
                "MAX_ENTRIES": 1000,
                "CULL_FREQUENCY": 3,
            },
        }
    }
else:
    # PRODUÇÃO - Redis
    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": f"redis://:{loader.get_env('REDIS_PASSWORD')}@redis:6379/1",
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
                "CONNECTION_POOL_CLASS": "redis.BlockingConnectionPool",
                "CONNECTION_POOL_KWARGS": {
                    "max_connections": 50,
                    "timeout": 20,
                },
                "MAX_ENTRIES": 10000,
                "CULL_FREQUENCY": 3,
                "IGNORE_EXCEPTIONS": True,  # IMPORTANTE: App continua se Redis cair
                "SOCKET_CONNECT_TIMEOUT": 5,  # 5 segundos
                "SOCKET_TIMEOUT": 5,
                "COMPRESSOR": "django_redis.compressors.zlib.ZlibCompressor",
                "PICKLE_VERSION": -1,  # Usa a última versão do pickle
            },
            "TIMEOUT": loader.get_int("REDIS_CACHE_TIMEOUT", default=300),
        }
    }


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

AUTH_USER_MODEL = "usuarios.Usuario"


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = "/static/"
STATICFILES_DIRS = [os.path.join(BASE_DIR, "static")]
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

if DEBUG:
    # DESENVOLVIMENTO
    STATICFILES_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"
    STATICFILES_FINDERS = [
        "django.contrib.staticfiles.finders.FileSystemFinder",
        "django.contrib.staticfiles.finders.AppDirectoriesFinder",
    ]
    WHITENOISE_USE_FINDERS = True
    WHITENOISE_AUTOREFRESH = DEBUG
    WHITENOISE_MANIFEST_STRICT = False
else:
    # PRODUÇÃO
    STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
    WHITENOISE_USE_FINDERS = False
    WHITENOISE_AUTOREFRESH = False
    WHITENOISE_MANIFEST_STRICT = True
    WHITENOISE_MAX_AGE = 31536000


# Configurações de e-mail

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = loader.get_env("EMAIL_HOST")
EMAIL_PORT = loader.get_int("EMAIL_PORT")
EMAIL_USE_TLS = loader.get_env("EMAIL_USE_TLS", "True", convert_to_bool=True)
EMAIL_USE_SSL = loader.get_env("EMAIL_USE_SSL", "False", convert_to_bool=True)
EMAIL_HOST_USER = loader.get_env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = loader.get_env("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = loader.get_env("DEFAULT_FROM_EMAIL")  # E-mail que aparecerá como remetente
CONTACT_EMAIL = loader.get_env("CONTACT_EMAIL")  # E-mail para receber os contatos do formulário
EMAIL_TIMEOUT = loader.get_int("EMAIL_TIMEOUT", default=30)  # Tempo limite em segundos
EMAIL_SUBJECT_PREFIX = f"{loader.get_env('EMAIL_SUBJECT_PREFIX')} "
