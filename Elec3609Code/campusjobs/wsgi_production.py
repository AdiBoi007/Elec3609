"""
WSGI config for PartTimeJob.in production deployment.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campusjobs.settings_production')

application = get_wsgi_application()
