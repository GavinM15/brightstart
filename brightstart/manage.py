#!/usr/bin/env python
"""Django's command-line utility for administrative tasks.

Run it from this folder, e.g. ``python manage.py runserver``, ``migrate`` or ``test``.
"""
import os
import sys


def main():
    """Run administrative tasks."""
    # Point Django at our settings module unless the caller already chose one.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
