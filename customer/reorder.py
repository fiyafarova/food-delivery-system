"""Repeat an owned order into the shared cart at current catalogue prices."""
from collections import defaultdict
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods
from core.models import FoodOrder
from .cart import MAX_QTY, read_session, write_session, format_money


@login_required
@require_http_methods(["GET", "POST"])
def repeat_order(request, order_id):
    order = get_object_or_404(FoodOrder.objects.select_related('restaurant').prefetch_related('items__food_item'),
                              pk=order_id, customer__user=request.user)
    quantities = defaultdict(int)
    dishes = {}
    skipped = []
    for item in order.items.all():
        food = item.food_item
        if not food.is_available or food.restaurant_id != order.restaurant_id:
            skipped.append(food.name)
        else:
            quantities[food.pk] += item.quantity
            dishes[food.pk] = food
    rows = [{'food': dishes[pk], 'quantity': min(qty, MAX_QTY),
             'total': format_money(dishes[pk].price * min(qty, MAX_QTY))}
            for pk, qty in sorted(quantities.items())]
    cart = read_session(request)
    snapshot = {'items': [[r['food'].pk, r['quantity'], str(r['food'].price)] for r in rows],
                'skipped': sorted(skipped), 'open': order.restaurant.is_open, 'cart': cart}
    token = signing.dumps(snapshot, salt=f'repeat-order:{request.user.pk}:{order.pk}')
    error = ''
    status = 200
    can_repeat = bool(rows) and order.restaurant.is_open
    if request.method == 'POST' and can_repeat:
        try:
            confirmed = signing.loads(request.POST.get('confirmation', ''),
                salt=f'repeat-order:{request.user.pk}:{order.pk}', max_age=3600)
        except signing.BadSignature:
            confirmed = None
        if confirmed != snapshot:
            error = _('The menu or cart has changed. Review the updated items and try again.')
            status = 409
        elif cart['items'] and request.POST.get('replace') != '1':
            error = _('Your cart already contains dishes. Confirm replacement to continue.')
            status = 409
        else:
            write_session(request, {'restaurant_id': order.restaurant_id,
                                   'items': {str(r['food'].pk): r['quantity'] for r in rows}})
            return redirect('customer:cart')
    return render(request, 'customer/repeat_order.html', {
        'order': order, 'rows': rows, 'skipped': skipped, 'confirmation': token,
        'can_repeat': can_repeat, 'replace_required': bool(cart['items']), 'error': error,
        'quantity_limited': any(qty > MAX_QTY for qty in quantities.values()),
        'total': format_money(sum(r['food'].price * r['quantity'] for r in rows)),
    }, status=status)
