from celery import shared_task
from apps.operations.alert_digest import get_open_alert_summary

@shared_task
def dispatch_daily_alert_digest():
    return get_open_alert_summary()
