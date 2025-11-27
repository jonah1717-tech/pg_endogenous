import os
from os import environ

# Minimal oTree/Django settings for local development

SESSION_CONFIGS = [
    dict(
        name='T1_exogenous_constant',
        display_name='T1: Exogenous, Constant Returns',
        num_demo_participants=20,
        app_sequence=['public_goods_firms'],
        group_formation='exogenous',
        returns_type='constant',
    ),
    dict(
        name='T2_exogenous_increasing',
        display_name='T2: Exogenous, Increasing Returns',
        num_demo_participants=20,
        app_sequence=['public_goods_firms'],
        group_formation='exogenous',
        returns_type='increasing',
    ),
]

# oTree default session config values (used to fill in missing keys)
SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=0.01,
    participation_fee=0.0,
    doc="",
)

INSTALLED_APPS = ['otree', 'public_goods_firms']

# Basic Django settings (sqlite for local dev)
SECRET_KEY = environ.get('OTREE_SECRET_KEY', 'change-me-locally')
DEBUG = True

BASE_DIR = os.path.dirname(__file__)

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}

LANGUAGE_CODE = 'en'
REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = True

# Admin credentials (for local dev you can set env var OTREE_ADMIN_PASSWORD)
ADMIN_USERNAME = environ.get('OTREE_ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD', 'password')
