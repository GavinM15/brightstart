"""
WSGI config for the BrightStart project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# Use our settings unless the environment already names a different module.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# The callable a production WSGI server (e.g. gunicorn) imports and runs.
application = get_wsgi_application()
