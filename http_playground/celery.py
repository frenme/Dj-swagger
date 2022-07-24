import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'http_playground.settings')

app = Celery('http_playground')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')