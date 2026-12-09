import json
from datetime import timedelta
from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from core.models import FoodOrder, Payment, Promo, OrderItem
from . import test_saved_cards


class CheckoutIntegrationTests(TestCase):
    setUp = test_saved_cards.SavedCardTests.setUp

    def test_preview_matches_order_for_database_promos_and_rejects_invalid(self):
        self.client.post(reverse('customer:cart_add'), {'dish_id': self.dish.pk})
        for code, kind, value in [('PERCENTTEST','Percentage','12.5'), ('FIXEDTEST','Fixed','2000')]:
            with self.subTest(code=code):
                Promo.objects.create(code=code,discount_type=kind,discount_value=value)
                preview=self.client.post(reverse('customer:preview_promo'), {'promo_code': code.lower()})
                self.assertEqual(preview.status_code,200)
                response=self.client.post(reverse('create_order'),json.dumps({'promo_code':code, 'card_id': self.card.pk,'discount_amount':'999999','total_amount':'1'}),content_type='application/json')
                self.assertEqual(response.status_code,201,response.content)
                order=FoodOrder.objects.get(pk=response.json()['order_id'])
                self.assertEqual(int(order.total_amount*100),preview.json()['total_minor'])
                self.assertEqual(int(order.discount_amount*100),preview.json()['discount_minor'])
                self.assertEqual(order.payment_card,self.card)
                self.client.post(reverse('customer:cart_add'), {'dish_id': self.dish.pk})
        for code, updates in [('INACTIVE',{'is_active':False}),('EXPIRED',{'valid_until':timezone.now()-timedelta(days=1)}),('FUTURE',{'valid_from':timezone.now()+timedelta(days=1)})]:
            Promo.objects.create(code=code,discount_type='Percentage',discount_value=10,**updates)
            self.assertEqual(self.client.post(reverse('customer:preview_promo'),{'promo_code':code}).status_code,400)
            self.assertEqual(self.client.post(reverse('create_order'),json.dumps({'promo_code':code}),content_type='application/json').status_code,400)
        self.assertEqual(self.client.post(reverse('customer:preview_promo'),{'promo_code':'FAKE'}).status_code,400)
        self.assertTrue(self.client.session['cart']['items'])

    def test_preview_recalculates_after_cart_changes_and_is_csrf_protected(self):
        Promo.objects.create(code='PREVIEW',discount_type='Percentage',discount_value=10)
        self.client.post(reverse('customer:cart_add'), {'dish_id':self.dish.pk})
        self.assertEqual(self.client.post(reverse('customer:preview_promo'),{'promo_code':'PREVIEW'}).json()['discount_minor'],10000)
        self.client.post(reverse('customer:cart_add'), {'dish_id':self.dish.pk})
        self.assertEqual(self.client.post(reverse('customer:preview_promo'),{'promo_code':'PREVIEW'}).json()['discount_minor'],20000)
        browser=Client(enforce_csrf_checks=True);browser.force_login(self.user)
        self.assertEqual(browser.post(reverse('customer:preview_promo'),{'promo_code':'PREVIEW'}).status_code,403)

    def test_checkout_creates_payment_and_staff_can_prepare(self):
        Promo.objects.create(code="PAYMENT10", discount_type="Percentage", discount_value=10)
        for card_id, method, status in [
            (None, Payment.Method.CASH, Payment.Status.PENDING),
            (self.card.pk, Payment.Method.CARD, Payment.Status.PAID),
        ]:
            with self.subTest(method=method):
                self.client.force_login(self.user)
                self.client.post(reverse("customer:cart_add"), {"dish_id": self.dish.pk})
                response = self.client.post(
                    reverse("create_order"),
                    json.dumps({"promo_code": "PAYMENT10", "card_id": card_id}),
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 201, response.content)
                order = FoodOrder.objects.get(pk=response.json()["order_id"])
                self.assertEqual(Payment.objects.filter(order=order).count(), 1)
                self.assertEqual(order.payment.payment_method, method)
                self.assertEqual(order.payment.payment_status, status)
                self.assertEqual(order.payment.amount, Decimal("900.00"))
                self.assertEqual(order.payment.amount, order.total_amount)
                self.client.force_login(self.other)
                page = self.client.post(
                    reverse("staff:change_status", args=[order.pk]),
                    {"status": "Preparing"}, follow=True,
                )
                order.refresh_from_db()
                self.assertEqual(order.status, "Preparing")
                self.assertNotContains(page, "Payment record is required.")
                self.assertNotContains(page, "Для начала приготовления нужна запись об оплате")

    def make_order(self, method=None, status='Pending'):
        order=FoodOrder.objects.create(customer=self.user.customer,restaurant=self.restaurant,total_amount=1000)
        if method:
            Payment.objects.create(order=order,amount=1000,payment_method=method,payment_status=status)
        return order

    def test_customer_cancel_refunds_and_preserves_history(self):
        order=self.make_order('Card','Paid')
        self.client.post(reverse('customer:cancel_order',args=[order.pk]))
        order.refresh_from_db();self.assertEqual(order.status,'Cancelled')
        self.assertEqual(Payment.objects.get(order=order).payment_status,'Refunded')
        self.assertTrue(FoodOrder.objects.filter(pk=order.pk).exists())

    def test_api_and_staff_share_payment_rules(self):
        self.client.force_login(self.other)
        for api in [True,False]:
            for method,status,allowed in [(None,'Pending',False),('Cash','Pending',True),('Card','Pending',False),('Card','Paid',True)]:
                with self.subTest(api=api,method=method,status=status):
                    order=self.make_order(method,status)
                    if api:
                        self.client.post(reverse('update_order_status',args=[order.pk]),json.dumps({'status':'Preparing'}),content_type='application/json')
                    else:
                        self.client.post(reverse('staff:change_status',args=[order.pk]),{'status':'Preparing'})
                    order.refresh_from_db();self.assertEqual(order.status,'Preparing' if allowed else 'Placed')
            for method in [None,'Card']:
                order=self.make_order(method,'Paid')
                if api:self.client.post(reverse('update_order_status',args=[order.pk]),json.dumps({'status':'Cancelled'}),content_type='application/json')
                else:self.client.post(reverse('staff:change_status',args=[order.pk]),{'status':'Cancelled'})
                order.refresh_from_db();self.assertEqual(order.status,'Cancelled')
                if method:self.assertEqual(Payment.objects.get(order=order).payment_status,'Refunded')

    def test_staff_total_includes_discount(self):
        from staff.views import order_total
        order=self.make_order();order.total_amount=Decimal('800');order.discount_amount=Decimal('200');order.save()
        OrderItem.objects.create(order=order,food_item=self.dish,quantity=1,unit_price=1000)
        self.assertEqual(order_total(order),Decimal('800'))

    def test_seed_codes_are_repeatable_and_preserve_team_settings(self):
        from importlib import import_module
        from types import SimpleNamespace
        from django.apps import apps
        seed = import_module('core.migrations.0009_seed_checkout_promos').seed_codes
        Promo.objects.filter(code__iexact='BITE10').delete()
        existing = Promo.objects.create(code='bite10', discount_type='Fixed', discount_value=321, is_active=False)
        seed(apps, SimpleNamespace(connection=SimpleNamespace(alias='default')))
        seed(apps, SimpleNamespace(connection=SimpleNamespace(alias='default')))
        existing.refresh_from_db()
        self.assertEqual(existing.discount_type,'Fixed')
        self.assertEqual(existing.discount_value,Decimal('321'))
        self.assertFalse(existing.is_active)
        self.assertEqual(Promo.objects.filter(code__iexact='BITE10').count(),1)
        for code in ['BITE5','LUNCH15','TASTY20','BITE25']:
            self.assertTrue(Promo.objects.filter(code=code,is_active=True).exists())
