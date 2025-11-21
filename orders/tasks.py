from celery import shared_task
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from django.db import transaction

from orders.models import Order, OrderStatus
from notifications.services.email_service import EmailNotificationService


@shared_task
def send_order_confirmation_email(order_id: int):
    try:
        from orders.models import Order
        order = Order.objects.select_related('user').get(id=order_id)

        context = {
            'order': order,
            'user': order.user,
            'site_url': settings.SITE_URL,
            'items': order.items.all()
        }

        EmailNotificationService.send_email(
            recipient=order.user.email,
            subject=f"Confirmation de commande #{order.id}",
            template_name="notifications/order_confirmation.html",
            context=context
        )

        return True
    except Exception as e:
        print(f"Error sending order confirmation: {e}")
        return False


@shared_task
def auto_cancel_unpaid_orders():
    """Annule les commandes non payées après 24h"""
    cutoff = timezone.now() - timedelta(hours=24)

    with transaction.atomic():
        unpaid_orders = Order.objects.filter(
            status=OrderStatus.PENDING,
            created_at__lte=cutoff,
            payment__status__in=['pending', 'initiated']
        )

        for order in unpaid_orders:
            order.status = OrderStatus.CANCELLED
            order.save()

            # Restocker les produits
            for item in order.items.all():
                item.product.stock += item.quantity
                item.product.save()

    return unpaid_orders.count()