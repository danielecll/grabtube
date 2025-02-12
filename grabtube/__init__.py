from __future__ import absolute_import, unicode_literals

# This will ensure that Celery is always imported when
# Django starts so that shared tasks will use this app.
from .celery import app as celery_app

__all__ = ('celery_app',)
"""
Package for grabtube.
"""
