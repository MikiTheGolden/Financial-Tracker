# Authors:
# Aleksandar Trajković 0071/2022
# Mihajlo Urošević 0244/2022

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Financial_Tracker.settings')

application = get_wsgi_application()
