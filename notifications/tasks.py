from __future__ import annotations

from celery import shared_task

from notifications.services.email_service import EmailNotificationService
from notifications.services.sms_service import SMSService
from notifications.services.push_service import PushService


@shared_task
def send_email_async(recipient, subject, template, context):
    return EmailNotificationService.send_email(
        recipient=recipient,
        subject=subject,
        template_name=template,
        context=context,
    )


@shared_task
def send_sms_async(recipient_phone, message):
    return SMSService.send_sms(recipient_phone, message)


@shared_task
def send_push_async(device_token, title, body):
    return PushService.send_push(device_token, title, body)
