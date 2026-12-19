"""
Root URL configuration for the BrightStart project.

Every request starts here. Django walks `urlpatterns` top to bottom and hands
the request to the first pattern that matches:

* ``/admin/`` goes to Django's built-in admin site (log in with a superuser).
* Everything else is delegated to the ``learning`` app's own URL list
  (``learning/urls.py``), which holds the storyboard screens and HTMX endpoints.

See https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Mounted at the site root, so learning's "login/" is served at /login/.
    path('', include('learning.urls')),
]
