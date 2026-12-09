"""Staff order pages: statuses in Russian, and the order list split into pages."""

from django.test import TestCase
from django.urls import reverse

from core.models import Customer, Delivery, FoodOrder
from restaurants.models import Restaurant

from .tests import make_test_data, make_user
from .views import ORDERS_PER_PAGE


class StatusTranslationTests(TestCase):
    def setUp(self):
        make_test_data()
        self.client.force_login(make_user("staff1", staff=True))

    def get(self, name, *args, **params):
        return self.client.get(reverse(name, args=args), params, HTTP_ACCEPT_LANGUAGE="ru")

    def test_order_list_shows_statuses_in_russian(self):
        response = self.get("staff:orders")
        for russian in ("Принят", "Готовится", "Доставлен", "Отменён"):
            self.assertContains(response, russian)
        self.assertNotContains(response, ">Placed<")

    def test_filter_still_uses_the_english_value_in_the_link(self):
        self.assertContains(self.get("staff:orders"), "?status=Placed")

    def test_order_page_shows_status_and_buttons_in_russian(self):
        response = self.get("staff:order_detail", 101)  # Placed -> buttons Preparing, Cancelled
        self.assertContains(response, "Принят")
        self.assertContains(response, 'value="Preparing"')  # the form still sends the English value
        self.assertContains(response, "Готовится")

    def test_delivery_status_in_russian(self):
        Delivery.objects.create(order_id=102, delivery_address="Almaty", delivery_status="Picked Up",
                                courier=make_user("arman", role="courier"), courier_name="Arman")
        self.assertContains(self.get("staff:order_detail", 102), "Курьер забрал заказ")

    def test_english_stays_english(self):
        response = self.client.get(reverse("staff:orders"), HTTP_ACCEPT_LANGUAGE="en")
        self.assertContains(response, ">Placed<")


class PaginationTests(TestCase):
    def setUp(self):
        make_test_data()  # Test Kitchen has orders 101-104
        self.client.force_login(make_user("staff1", staff=True))
        kitchen = Restaurant.objects.get(name="Test Kitchen")
        customer = Customer.objects.order_by("pk").first()
        for number in range(1001, 1001 + ORDERS_PER_PAGE):  # 20 more Placed orders
            FoodOrder.objects.create(order_id=number, customer=customer, restaurant=kitchen, status="Placed")

    def ids(self, **params):
        return [o["id"] for o in self.client.get(reverse("staff:orders"), params).context["orders"]]

    def test_first_page_has_twenty_newest_orders(self):
        self.assertEqual(self.ids(), list(range(1020, 1000, -1)))

    def test_second_page_has_the_rest(self):
        self.assertEqual(self.ids(page=2), [104, 103, 102, 101])

    def test_wrong_page_number_shows_a_valid_page(self):
        self.assertEqual(self.ids(page="abc"), self.ids())
        self.assertEqual(self.ids(page=99), [104, 103, 102, 101])

    def test_status_filter_is_kept_on_the_next_page_link(self):
        response = self.client.get(reverse("staff:orders"), {"status": "Placed"})
        self.assertContains(response, "?status=Placed&amp;page=2")
        self.assertEqual(self.ids(status="Placed", page=2), [101])
