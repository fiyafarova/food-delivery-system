"""Order transitions shared by API, restaurant staff and customer cancellation."""
from django.db import transaction
from django.utils.translation import gettext as _
from .models import FoodOrder, Payment, Delivery
from .statuses import TRANSITIONS
from .delivery import finish


class OrderTransitionError(Exception):
    pass


@transaction.atomic
def transition_order(order_id, new_status, *, expected_status=None, customer_id=None):
    order = FoodOrder.objects.select_for_update().get(pk=order_id)
    if customer_id is not None and order.customer_id != customer_id:
        raise OrderTransitionError(_("This status change is not allowed."))
    if expected_status is not None and order.status != expected_status:
        raise OrderTransitionError(_("The order changed. Refresh the page and try again."))
    if new_status not in TRANSITIONS.get(order.status, []):
        raise OrderTransitionError(_("This status change is not allowed."))
    payment = Payment.objects.select_for_update().filter(order=order).first()
    if order.status == FoodOrder.Status.PLACED and new_status == FoodOrder.Status.PREPARING:
        if payment is None:
            raise OrderTransitionError(_("Payment record is required."))
        if payment.payment_method == Payment.Method.CARD and payment.payment_status != Payment.Status.PAID:
            raise OrderTransitionError(_("Card payment must be completed first."))
    order.status = new_status
    order.save(update_fields=["status"])
    if new_status == FoodOrder.Status.CANCELLED and payment is not None:
        payment.payment_status = Payment.Status.REFUNDED
        payment.save(update_fields=["payment_status"])
    if new_status == FoodOrder.Status.DELIVERED:
        delivery = Delivery.objects.select_for_update().filter(order=order).first()
        if delivery:
            finish(delivery)
    return order
