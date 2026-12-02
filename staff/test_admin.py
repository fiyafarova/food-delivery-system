"""Admin panel (/admin/): who can open it, every list page works, search and the courier choice."""

from django.contrib import admin
from django.test import TestCase
from django.urls import reverse

from core.models import Delivery, Promo

from .tests import make_test_data, make_user


class AdminPanelTests(TestCase):
    def setUp(self):
        make_test_data()
        self.admin_user = make_user("boss", role="admin", is_staff=True, is_superuser=True)
        self.client.force_login(self.admin_user)

    def test_every_registered_model_has_a_working_list_page(self):
        for model in admin.site._registry:
            url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist")
            with self.subTest(model=model.__name__):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_every_registered_model_has_a_working_add_page(self):
        for model in admin.site._registry:
            url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_add")
            with self.subTest(model=model.__name__):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_search_dishes_by_name(self):
        response = self.client.get(reverse("admin:restaurants_fooditem_changelist"), {"q": "pizz"})
        self.assertEqual([d.name for d in response.context["cl"].result_list], ["Pizza"])

    def test_filter_orders_by_status(self):
        response = self.client.get(reverse("admin:core_foodorder_changelist"), {"status__exact": "Delivered"})
        self.assertEqual([o.order_id for o in response.context["cl"].result_list], [103])

    def test_admin_creates_promo_code(self):
        self.client.post(reverse("admin:core_promo_add"), {
            "code": "BITE10", "discount_type": "Percentage", "discount_value": "10", "is_active": "on"})
        self.assertTrue(Promo.objects.filter(code="BITE10", is_active=True).exists())

    def test_only_couriers_can_be_chosen_for_a_delivery(self):
        courier = make_user("arman", role="courier")
        delivery = Delivery.objects.create(order_id=102, delivery_address="Almaty")
        response = self.client.get(reverse("admin:core_delivery_change", args=[delivery.pk]))
        choices = response.context["adminform"].form.fields["courier"].queryset
        self.assertEqual(list(choices), [courier])


class AdminAccessTests(TestCase):
    def setUp(self):
        make_test_data()

    def test_guest_is_sent_to_admin_login(self):
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_customer_manager_and_courier_cannot_open_admin(self):
        for user in (make_user("cust"), make_user("owner_x", role="owner"), make_user("arman", role="courier")):
            self.client.force_login(user)
            with self.subTest(user=user.username):
                self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)
