import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mazan_legal.settings')
app = Celery('mazan_legal')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
