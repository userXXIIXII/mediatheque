from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-$dda$h0sd=#wf3$3%)l7d%9_^x$--r6tg&l2*+j9=f02t88m#n'

DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'catalogue',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'mediatheque_db',
        'USER': 'root',
        'PASSWORD': '',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = 'static/'


# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

LOGIN_URL = "connexion"
LOGIN_REDIRECT_URL = "menuBibliothecaire"
LOGOUT_REDIRECT_URL = "connexion"

# Config pour les logs
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False, # empêche de désactiver les logs internes de DJango
    # A quoi ressemble le message
    'formatters': {
        'verbose': {
            # format du message
            # niveau de message, date et heure, nom du fichier Python concerné, texte que j'écris dans logger.info()
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    # Où envoyer les logs
    'handlers': {
        # affiche le log en direct dans le terminal
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        # écrit et sauvegarde dans le fichier mediatheque.log
        'file': {
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'mediatheque.log',
            'formatter': 'verbose',
            # pour que les accents français
            'encoding': 'utf-8',
        },
    },
    # Qui écoute et quoi enregistrer
    'loggers': {
        # mediatheque declaré comme logger
        'mediatheque': {
            # chemins de ces messages
            'handlers': ['console', 'file'],
            # le seuil minimum d'enregistrement, à partir de INFO à CRITICAL
            'level': 'INFO',
            # autorise le message à remonter aussi vers les loggers parents si besoin
            'propagate': True,
        },
    },
}