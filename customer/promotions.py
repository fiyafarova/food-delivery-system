"""Read-only checkout preview using the team's Promo table."""
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST
from core.models import Promo
from .cart import build_cart


@login_required
@require_POST
def preview_promo(request):
    code = request.POST.get("promo_code", "").strip().upper()
    cart = build_cart(request)
    if not cart["can_checkout"]:
        return JsonResponse({"error": _("Your cart is empty.")}, status=400)
    promo = Promo.objects.filter(code__iexact=code, is_active=True).first() if len(code) <= 30 else None
    now = timezone.now()
    if promo is None or (promo.valid_from and now < promo.valid_from) or (promo.valid_until and now > promo.valid_until):
        return JsonResponse({"error": _("Invalid or inactive promo code.")}, status=400)
    subtotal = Decimal(cart["subtotal_minor"]) / 100
    discount = (subtotal * promo.discount_value / 100).quantize(Decimal("0.01")) if promo.discount_type == "Percentage" else promo.discount_value
    discount = min(discount, subtotal)
    return JsonResponse({"promo_code": promo.code.upper(), "discount_minor": int(discount * 100),
                         "total_minor": int((subtotal - discount) * 100)})
