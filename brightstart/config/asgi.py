"""
ASGI config for the BrightStart project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

# Use our settings unless the environment already names a different module.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# The callable a production ASGI server (e.g. uvicorn) imports and runs.
application = get_asgi_application()
