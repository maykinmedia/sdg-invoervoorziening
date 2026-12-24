# ruff: noqa: F405
import os

from django.urls import reverse_lazy

import sentry_sdk

from .api import *  # noqa
from .types.exceptions import OrganizationTypeException
from .types.organization import available_org_types
from .utils import config, get_sentry_integrations

# Build paths inside the project, so further paths can be defined relative to
# the code root.

DJANGO_PROJECT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.path.pardir)
)
BASE_DIR = os.path.abspath(
    os.path.join(DJANGO_PROJECT_DIR, os.path.pardir, os.path.pardir)
)

#
# Core Django settings
#
SITE_ID = config("SITE_ID", default=1)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config("SECRET_KEY")

# NEVER run with DEBUG=True in production-like environments
DEBUG = config("DEBUG", default=False)

# = domains we're running on
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="", split=True)

IS_HTTPS = config("IS_HTTPS", default=not DEBUG)

# Internationalization
# https://docs.djangoproject.com/en/2.0/topics/i18n/

LANGUAGE_CODE = "nl-nl"

TIME_ZONE = "Europe/Amsterdam"  # note: this *may* affect the output of DRF datetimes

USE_I18N = True

USE_L10N = True

USE_TZ = False

USE_THOUSAND_SEPARATOR = True

#
# DATABASE and CACHING setup
#
DATABASES = {
    "default": {
        "ENGINE": config("DB_ENGINE", "django.db.backends.postgresql"),
        "NAME": config("DB_NAME", "sdg"),
        "USER": config("DB_USER", "sdg"),
        "PASSWORD": config("DB_PASSWORD", "sdg"),
        "HOST": config("DB_HOST", "localhost"),
        "PORT": config("DB_PORT", 5432),
    }
}

# keep the current schema for now and deal with migrating to BigAutoField later, see
# https://docs.djangoproject.com/en/4.0/ref/settings/#std:setting-DEFAULT_AUTO_FIELD
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": f"redis://{config('CACHE_DEFAULT', 'localhost:6379/0')}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
        },
    },
    "axes": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": f"redis://{config('CACHE_AXES', 'localhost:6379/0')}",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
        },
    },
}

#
# APPLICATIONS enabled for this project
#

INSTALLED_APPS = [
    # Note: contenttypes should be first, see Django ticket #10827
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    # NOTE: If enabled, at least one Site object is required and
    # uncomment SITE_ID above.
    "django.contrib.sites",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.forms",
    # Admin auth
    "django_otp",
    "django_otp.plugins.otp_static",
    "django_otp.plugins.otp_totp",
    "two_factor",
    "two_factor.plugins.webauthn",
    "maykin_2fa",
    "rijkshuisstijl",
    # Optional applications.
    "ordered_model",
    "django_admin_index",
    "django.contrib.admin",
    # 'django.contrib.admindocs',
    "django.contrib.humanize",
    # 'django.contrib.sitemaps',
    # External applications.
    "django_better_admin_arrayfield",
    "axes",
    "sniplates",
    "hijack",
    "hijack.contrib.admin",
    "markdownx",
    "markdownify",
    "allauth",
    "allauth.account",
    "django_celery_beat",
    "django_filters",
    "vng_api_common",
    "vng_api_common.authorizations",
    "simple_certmanager",
    "drf_spectacular",
    "rest_framework",
    "timeline_logger",
    "solo",
    "zgw_consumers",
    "privates",
    # SDG applications
    "sdg.api",
    "sdg.cmsapi",
    "sdg.components",
    "sdg.core",
    "sdg.utils",
    "sdg.accounts",
    "sdg.services",
    "sdg.producten",
    "sdg.organisaties",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # 'django.middleware.locale.LocaleMiddleware',
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "hijack.middleware.HijackUserMiddleware",
    "axes.middleware.AxesMiddleware",
    "maykin_2fa.middleware.OTPMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "vng_api_common.authorizations.middleware.AuthMiddleware",
    "vng_api_common.middleware.APIVersionHeaderMiddleware",
]

ROOT_URLCONF = "sdg.urls"

# List of callables that know how to import templates from various sources.
TEMPLATE_LOADERS = (
    "django.template.loaders.filesystem.Loader",
    "django.template.loaders.app_directories.Loader",
)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(DJANGO_PROJECT_DIR, "templates")],
        "APP_DIRS": False,  # conflicts with explicity specifying the loaders
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "sdg.utils.context_processors.settings",
                "sdg.utils.context_processors.has_new_notifications",
            ],
            "loaders": TEMPLATE_LOADERS,
        },
    },
]
FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

WSGI_APPLICATION = "sdg.wsgi.application"

# Translations
LOCALE_PATHS = (os.path.join(DJANGO_PROJECT_DIR, "conf", "locale"),)

#
# SERVING of static and media files
#

STATIC_URL = "/static/"

STATIC_ROOT = os.path.join(BASE_DIR, "static")

# Additional locations of static files
STATICFILES_DIRS = [
    os.path.join(DJANGO_PROJECT_DIR, "static"),
    os.path.join(BASE_DIR, "node_modules", "flag-icon-css"),
]

# List of finder classes that know how to find static files in
# various locations.
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
    # 'django.contrib.staticfiles.finders.DefaultStorageFinder',
]

MEDIA_ROOT = os.path.join(BASE_DIR, "media")

MEDIA_URL = "/media/"

FILE_UPLOAD_PERMISSIONS = 0o644

#
# Sending EMAIL
#
EMAIL_HOST = config("EMAIL_HOST", default="localhost")
EMAIL_PORT = config(
    "EMAIL_PORT", default=25
)  # disabled on Google Cloud, use 487 instead
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=False)
EMAIL_TIMEOUT = 10

DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", "sdg@example.com")

#
# LOGGING
#
LOG_STDOUT = config("LOG_STDOUT", default=False)

LOGGING_DIR = os.path.join(BASE_DIR, "log")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "%(asctime)s %(levelname)s %(name)s %(module)s %(process)d %(thread)d  %(message)s"
        },
        "timestamped": {"format": "%(asctime)s %(levelname)s %(name)s  %(message)s"},
        "simple": {"format": "%(levelname)s  %(message)s"},
        "performance": {
            "format": "%(asctime)s %(process)d | %(thread)d | %(message)s",
        },
    },
    "filters": {
        "require_debug_false": {"()": "django.utils.log.RequireDebugFalse"},
    },
    "handlers": {
        "mail_admins": {
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "django.utils.log.AdminEmailHandler",
        },
        "null": {
            "level": "DEBUG",
            "class": "logging.NullHandler",
        },
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "timestamped",
        },
        "django": {
            "level": "DEBUG",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(LOGGING_DIR, "django.log"),
            "formatter": "verbose",
            "maxBytes": 1024 * 1024 * 10,  # 10 MB
            "backupCount": 10,
        },
        "project": {
            "level": "DEBUG",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(LOGGING_DIR, "sdg.log"),
            "formatter": "verbose",
            "maxBytes": 1024 * 1024 * 10,  # 10 MB
            "backupCount": 10,
        },
        "performance": {
            "level": "INFO",
            "class": "logging.handlers.RotatingFileHandler",
            "filename": os.path.join(LOGGING_DIR, "performance.log"),
            "formatter": "performance",
            "maxBytes": 1024 * 1024 * 10,  # 10 MB
            "backupCount": 10,
        },
    },
    "loggers": {
        "sdg": {
            "handlers": ["project"] if not LOG_STDOUT else ["console"],
            "level": "INFO",
            "propagate": True,
        },
        "django.request": {
            "handlers": ["django"] if not LOG_STDOUT else ["console"],
            "level": "ERROR",
            "propagate": True,
        },
        "django.template": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": True,
        },
    },
}

#
# AUTH settings - user accounts, passwords, backends...
#
AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Allow logging in with both username+password and email+password
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesBackend",
    "sdg.accounts.backends.UserModelEmailBackend",
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

SESSION_COOKIE_NAME = "sdg_sessionid"
SESSION_ENGINE = "django.contrib.sessions.backends.cache"

LOGIN_URL = reverse_lazy("login_dashboard")
LOGIN_REDIRECT_URL = reverse_lazy("core:home")
LOGOUT_REDIRECT_URL = reverse_lazy("core:home")

#
# SECURITY settings
#
SESSION_COOKIE_SECURE = IS_HTTPS
SESSION_COOKIE_HTTPONLY = True

CSRF_COOKIE_SECURE = IS_HTTPS

X_FRAME_OPTIONS = "DENY"

#
# FIXTURES
#

FIXTURE_DIRS = (os.path.join(DJANGO_PROJECT_DIR, "fixtures"),)

#
# Custom settings
#
PROJECT_NAME = "sdg"
ENVIRONMENT = config("ENVIRONMENT", "")
SHOW_ALERT = True

if "GIT_SHA" in os.environ:
    GIT_SHA = config("GIT_SHA", "")
# in docker (build) context, there is no .git directory
elif os.path.exists(os.path.join(BASE_DIR, ".git")):
    try:
        import git
    except ImportError:
        GIT_SHA = None
    else:
        repo = git.Repo(search_parent_directories=True)
        GIT_SHA = repo.head.object.hexsha
else:
    GIT_SHA = None

RELEASE = config("RELEASE", GIT_SHA)

PERIODIC_TASKS_FIXTURE = config("PERIODIC_TASKS_FIXTURE", default="periodic_tasks")
assert PERIODIC_TASKS_FIXTURE == "periodic_tasks" or "periodic_tasks_production"

##############################
#                            #
# 3RD PARTY LIBRARY SETTINGS #
#                            #
##############################

#
# Django-Admin-Index
#
ADMIN_INDEX_SHOW_REMAINING_APPS = False
ADMIN_INDEX_AUTO_CREATE_APP_GROUP = False
ADMIN_INDEX_SHOW_REMAINING_APPS_TO_SUPERUSERS = True
# ADMIN_INDEX_DISPLAY_DROP_DOWN_MENU_CONDITION_FUNCTION = (
#     "openforms.utils.django_two_factor_auth.should_display_dropdown_menu"
# )

#
# DJANGO-AXES (4.0+)
#
AXES_CACHE = "axes"  # refers to CACHES setting
# The number of login attempts allowed before a record is created for the
# failed logins. Default: 3
AXES_FAILURE_LIMIT = 10
# If set, defines a period of inactivity after which old failed login attempts
# will be forgotten. Can be set to a python timedelta object or an integer. If
# an integer, will be interpreted as a number of hours. Default: None
AXES_COOLOFF_TIME = 1
# If set, specifies a template to render when a user is locked out. Template
# receives cooloff_time and failure_limit as context variables. Default: None
AXES_LOCKOUT_TEMPLATE = "account_blocked.html"
AXES_LOCKOUT_PARAMETERS = [["ip_address", "user_agent", "username"]]
AXES_BEHIND_REVERSE_PROXY = IS_HTTPS

# The default meta precedence order
IPWARE_META_PRECEDENCE_ORDER = (
    "HTTP_X_FORWARDED_FOR",
    "X_FORWARDED_FOR",  # <client>, <proxy1>, <proxy2>
    "HTTP_CLIENT_IP",
    "HTTP_X_REAL_IP",
    "HTTP_X_FORWARDED",
    "HTTP_X_CLUSTER_CLIENT_IP",
    "HTTP_FORWARDED_FOR",
    "HTTP_FORWARDED",
    "HTTP_VIA",
    "REMOTE_ADDR",
)


#
# SENTRY - error monitoring
#
SENTRY_DSN = config("SENTRY_DSN", None)

#
# MAYKIN-2FA
#

# Uses django-two-factor-auth under the hood, so relevant upstream package settings
# apply too.
#

# we run the admin site monkeypatch instead.
TWO_FACTOR_PATCH_ADMIN = False
# Relying Party name for WebAuthn (hardware tokens)
TWO_FACTOR_WEBAUTHN_RP_NAME = "SDG Invoervoorziening - admin"
# use platform for fingerprint readers etc., or remove the setting to allow any.
# cross-platform would limit the options to devices like phones/yubikeys
TWO_FACTOR_WEBAUTHN_AUTHENTICATOR_ATTACHMENT = "cross-platform"
# add entries from AUTHENTICATION_BACKENDS that already enforce their own two-factor
# auth, avoiding having some set up MFA again in the project.
MAYKIN_2FA_ALLOW_MFA_BYPASS_BACKENDS = []


if SENTRY_DSN:
    SENTRY_CONFIG = {
        "dsn": SENTRY_DSN,
        "environment": ENVIRONMENT,
        "release": RELEASE,
    }

    sentry_sdk.init(
        **SENTRY_CONFIG, integrations=get_sentry_integrations(), send_default_pii=True
    )

# Elastic APM
ELASTIC_APM_SERVER_URL = os.getenv("ELASTIC_APM_SERVER_URL", None)
ELASTIC_APM = {
    "SERVICE_NAME": f"sdg {ENVIRONMENT}",
    "SECRET_TOKEN": config("ELASTIC_APM_SECRET_TOKEN", "default"),
    "SERVER_URL": ELASTIC_APM_SERVER_URL,
}
if not ELASTIC_APM_SERVER_URL:
    ELASTIC_APM["ENABLED"] = False
    ELASTIC_APM["SERVER_URL"] = "http://localhost:8200"

# django-allauth
ACCOUNT_ALLOW_REGISTRATION = os.getenv("DJANGO_ACCOUNT_ALLOW_REGISTRATION", False)
ACCOUNT_LOGIN_METHODS = ["email"]
ACCOUNT_USER_MODEL_USERNAME_FIELD = "email"
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 56
ACCOUNT_PREVENT_ENUMERATION = False
ACCOUNT_PRESERVE_USERNAME_CASING = False

# SDG Invitations
INVITATION_TEMPLATE = "core/email/invitation.html"
INVITATION_SUBJECT = "Activeer je account invoervoorziening SDG {org_type_name_plural}"

ACCOUNT_ADAPTER = "sdg.accounts.adapters.AccountAdapter"

# Markdown
MARKDOWNIFY = {
    "default": {
        "WHITELIST_TAGS": [
            "table",
            "thead",
            "tbody",
            "th",
            "tr",
            "td",
            "a",
            "abbr",
            "acronym",
            "b",
            "blockquote",
            "em",
            "i",
            "li",
            "ol",
            "p",
            "strong",
            "ul",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "code",
            "br",
        ],
        "MARKDOWN_EXTENSIONS": ["markdown.extensions.extra"],
    }
}

# Celery
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/4")
CELERY_RESULT_BACKEND = CELERY_BROKER_URL
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_TIME_LIMIT = 60 * 60  # 1 hour
CELERY_TASK_SOFT_TIME_LIMIT = 50 * 60  # 50 minutes
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"
SILENCED_SYSTEM_CHECKS = ["utils.E001"]

# Django privates
PRIVATE_MEDIA_ROOT = os.path.join(BASE_DIR, "private_media")
PRIVATE_MEDIA_URL = "/private-media/"
SENDFILE_BACKEND = config("SENDFILE_BACKEND", default="django_sendfile.backends.nginx")
SENDFILE_ROOT = PRIVATE_MEDIA_ROOT
SENDFILE_URL = PRIVATE_MEDIA_URL
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "privates": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {
            "location": PRIVATE_MEDIA_ROOT,
            "base_url": PRIVATE_MEDIA_URL,
        },
    },
}

# Subpath (optional)
# This environment variable can be configured during deployment.
if SUBPATH := config("SUBPATH", None):
    SUBPATH = f"/{SUBPATH.strip('/')}"

    if SUBPATH != "/":
        MARKDOWNX_URLS_PATH = f"{SUBPATH}/markdownx/markdownify/"
        MARKDOWNX_UPLOAD_URLS_PATH = f"{SUBPATH}/markdownx/upload/"

# django-solo
SOLO_CACHE = "default"

# organization type
SDG_ORGANIZATION_TYPE = config(
    "SDG_ORGANIZATION_TYPE", default="municipality", transform=str.lower
)
if SDG_ORGANIZATION_TYPE not in available_org_types:
    raise OrganizationTypeException(
        f"SDG_ORGANIZATION_TYPE must be one of {', '.join(available_org_types)}"
    )


SDG_CMS_ENABLED = config("SDG_CMS_ENABLED", default=True)
SDG_CMS_PRODUCTS_DISABLED = config("SDG_CMS_PRODUCTS_DISABLED", default=False)

SDG_API_SERVER_INSTANCES = []
SDG_API_URL_TEST = config("SDG_API_URL_TEST", None)
SDG_API_URL_ACC = config("SDG_API_URL_ACC", None)
SDG_API_URL_PROD = config("SDG_API_URL_PROD", None)

if SDG_API_URL_TEST:
    SDG_API_SERVER_INSTANCES.append(
        {
            "url": SDG_API_URL_TEST,
            "description": "Test",
        }
    )

if SDG_API_URL_ACC:
    SDG_API_SERVER_INSTANCES.append(
        {
            "url": SDG_API_URL_ACC,
            "description": "Acceptatie",
        }
    )

if SDG_API_URL_PROD:
    SDG_API_SERVER_INSTANCES.append(
        {
            "url": SDG_API_URL_PROD,
            "description": "Productie",
        }
    )

SDG_LOCALIZED_FORM_FIELDS = [
    "product_titel_decentraal",
    "specifieke_tekst",
    "vereisten",
    "bewijs",
    "procedure_beschrijving",
    "kosten_en_betaalmethoden",
    "uiterste_termijn",
    "bezwaar_en_beroep",
    "wtd_bij_geen_reactie",
    "verwijzing_links",
    "decentrale_procedure_link",
    "decentrale_procedure_label",
]

# check if both decentrale_procedure_label and decentrale_procedure_link are in the SDG_LOCALIZED_FORM_FIELDS or neither are.
assert (
    "decentrale_procedure_link" in SDG_LOCALIZED_FORM_FIELDS
    and "decentrale_procedure_label" in SDG_LOCALIZED_FORM_FIELDS
    or "decentrale_procedure_link" not in SDG_LOCALIZED_FORM_FIELDS
    and "decentrale_procedure_label" not in SDG_LOCALIZED_FORM_FIELDS
)

SPECTACULAR_SETTINGS["SERVERS"] = SDG_API_SERVER_INSTANCES

SDG_API_WHITELISTING_ENABLED = config("SDG_API_WHITELISTING_ENABLED", default=True)
CLIENT_IP_HTTP_HEADER = config("CLIENT_IP_HTTP_HEADER", default="X-Real-IP")

SDG_MAIL_TEXT_CHANGES_EVERY_DAYS = config("SDG_MAIL_TEXT_CHANGES_EVERY_DAYS", default=7)

# Published Product Links make sure to include [product] and {organisation} in the template instead of the product and organisation name.

SDG_DOP_URL_TEMPLATE_NL = config(
    "SDG_DOP_URL_TEMPLATE_NL",
    default="{product_url}gemeente/{organisation}/",
)
SDG_DOP_URL_TEMPLATE_EN = config(
    "SDG_DOP_URL_TEMPLATE_EN",
    default="{product_url}municipality/{organisation}/",
)
SDG_DPC_URL_TEMPLATE_NL = config(
    "SDG_DPC_URL_TEMPLATE_NL",
    default="{product_url}/gemeente-{organisation}",
)
SDG_DPC_URL_TEMPLATE_EN = config(
    "SDG_DPC_URL_TEMPLATE_EN",
    default="{product_url}/municipality-{organisation}",
)

for template in [
    SDG_DOP_URL_TEMPLATE_NL,
    SDG_DOP_URL_TEMPLATE_EN,
    SDG_DPC_URL_TEMPLATE_NL,
    SDG_DPC_URL_TEMPLATE_EN,
]:
    assert "{product_url}" in template
    assert "{organisation}" in template


SDG_PRESS_THROUGH_DAYS = config("SDG_PRESS_THROUGH_DAYS", 30)
