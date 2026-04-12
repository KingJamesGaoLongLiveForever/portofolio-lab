"""WSGI entry for production servers (e.g. gunicorn on VCM)."""

from app import create_app

application = create_app()
