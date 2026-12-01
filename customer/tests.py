import json
from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from core.models import Customer, FoodOrder, OrderItem, Payment, FoodReview
from restaurants.models import FoodItem, Restaurant
from staff.permissions import STAFF_GROUP

class CustomerPageTests(TestCase):

    def test_menu_opens(self):
        response = self.client.get(reverse("customer:menu"))

        self.assertEqual(response.status_code, 200)

    def test_profile_requires_login_and_opens_for_customer(self):
        url = reverse("customer:profile")
        self.assertEqual(self.client.get(url).status_code, 302)

        user = get_user_model().objects.create_user(
            username="profile-customer", email="profile@example.test"
        )
        self.client.force_login(user)
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/profile.html")

    def test_favorites_opens(self):
        response = self.client.get(reverse("customer:favorites"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/favorites.html")

    def test_unknown_page_returns_404(self):
        response = self.client.get("/this-page-does-not-exist/")

        self.assertEqual(response.status_code, 404)


class CheckoutIntegrationTests(TestCase):
    def setUp(self):
        from restaurants.models import Restaurant, FoodItem
        self.user = get_user_model().objects.create_user(username="checkout-buyer", email="buyer@example.test")
        owner = get_user_model().objects.create_user(username="checkout-owner", email="owner@example.test", role="owner")
        self.restaurant = Restaurant.objects.create(name="Checkout kitchen", owner=owner, address="Abay 1")
        self.dish = FoodItem.objects.create(restaurant=self.restaurant, name="Pizza", price=2500)

    def test_checkout_requires_login(self):
        self.assertRedirects(
            self.client.get(reverse("customer:checkout")),
            reverse("customer:login") + "?next=" + reverse("customer:checkout"),
        )

    def test_customer_cart_creates_order_with_csrf_and_order_page(self):
        import json
        from django.test import Client
        from core.models import FoodOrder
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.user)
        browser.get(reverse("customer:menu"))
        token = browser.cookies["csrftoken"].value
        added = browser.post(reverse("customer:cart_add"),
                             {"dish_id": self.dish.pk}, HTTP_X_CSRFTOKEN=token)
        self.assertEqual(added.status_code, 302)
        page = browser.get(reverse("customer:checkout"))
        self.assertContains(page, 'id="place-order"')
        self.assertContains(page, 'id="checkout-payable"')
        response = browser.post(
            reverse("create_order"),
            json.dumps({"phone": "+77012345678", "address": "Abay 2"}),
            content_type="application/json", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201, response.content)
        order = FoodOrder.objects.get(pk=response.json()["order_id"])
        self.assertEqual(order.customer.user, self.user)
        self.assertEqual(order.restaurant, self.restaurant)
        self.assertEqual(order.total_amount, 2500)
        self.assertEqual(browser.get(reverse("customer:order_status", args=[order.pk])).status_code, 200)
        self.assertFalse(browser.session["cart"]["items"])

    def test_russian_order_labels(self):
        from django.utils.translation import override, gettext
        with override("ru"):
            self.assertEqual(gettext("Order"), "Заказ")
            self.assertEqual(gettext("Date"), "Дата")
            self.assertEqual(gettext("Status"), "Статус")
            self.assertEqual(gettext("Total"), "Итого")


class FoodReviewTests(TestCase):

    def setUp(self):
        from restaurants.models import Restaurant, FoodItem
        from core.models import Customer, FoodOrder, OrderItem

        User = get_user_model()

        self.user = User.objects.create_user(
            username="review-customer",
            email="review@example.test",
            password="testpass123",
        )

        self.other_user = User.objects.create_user(
            username="other-customer",
            email="other@example.test",
            password="testpass123",
        )

        owner = User.objects.create_user(
            username="review-owner",
            email="owner-review@example.test",
            role="owner",
        )

        self.restaurant = Restaurant.objects.create(
            name="Review Kitchen",
            owner=owner,
            address="Abay 1",
        )

        self.dish = FoodItem.objects.create(
            restaurant=self.restaurant,
            name="Review Pizza",
            price=2500,
        )

        self.customer = Customer.objects.create(
            user=self.user,
            name="Review Customer",
            phone="+77011110001",
            address="Almaty",
        )

        self.other_customer = Customer.objects.create(
            user=self.other_user,
            name="Other Customer",
            phone="+77011110002",
            address="Almaty",
        )

        self.order = FoodOrder.objects.create(
            customer=self.customer,
            restaurant=self.restaurant,
            status=FoodOrder.Status.DELIVERED,
            total_amount=2500,
        )

        self.order_item = OrderItem.objects.create(
            order=self.order,
            food_item=self.dish,
            quantity=1,
            unit_price=2500,
        )

        self.review_url = reverse(
            "customer:submit_review",
            args=[self.order.pk, self.dish.pk],
        )

    def test_customer_can_submit_review(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": "5", "comment": "Very delicious!"},
        )

        from core.models import FoodReview

        self.assertRedirects(
            response,
            reverse("customer:order_status", args=[self.order.pk]),
        )

        review = FoodReview.objects.get(
            customer=self.customer,
            food_item=self.dish,
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Very delicious!")

    def test_customer_can_update_existing_review(self):
        from core.models import FoodReview

        FoodReview.objects.create(
            customer=self.customer,
            food_item=self.dish,
            rating=3,
            comment="Average",
        )

        self.client.force_login(self.user)

        self.client.post(
            self.review_url,
            {"rating": "5", "comment": "Excellent!"},
        )

        reviews = FoodReview.objects.filter(
            customer=self.customer,
            food_item=self.dish,
        )

        self.assertEqual(reviews.count(), 1)
        self.assertEqual(reviews.first().rating, 5)
        self.assertEqual(reviews.first().comment, "Excellent!")

    def test_review_requires_delivered_order(self):
        self.order.status = FoodOrder.Status.PREPARING
        self.order.save()

        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": "5", "comment": "Good"},
        )

        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_review_another_customers_order(self):
        from core.models import FoodOrder, OrderItem

        other_order = FoodOrder.objects.create(
            customer=self.other_customer,
            restaurant=self.restaurant,
            status=FoodOrder.Status.DELIVERED,
            total_amount=2500,
        )

        OrderItem.objects.create(
            order=other_order,
            food_item=self.dish,
            quantity=1,
            unit_price=2500,
        )

        other_order_url = reverse(
            "customer:submit_review",
            args=[other_order.pk, self.dish.pk],
        )

        self.client.force_login(self.user)

        response = self.client.post(
            other_order_url,
            {"rating": "5", "comment": "Good"},
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_rating_is_rejected(self):
        from core.models import FoodReview

        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": "6", "comment": "Good"},
        )

        self.assertRedirects(
            response,
            reverse("customer:order_status", args=[self.order.pk]),
        )

        self.assertFalse(
            FoodReview.objects.filter(
                customer=self.customer,
                food_item=self.dish,
            ).exists()
        )

    def test_review_page_opens_for_delivered_order(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("customer:order_status", args=[self.order.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rate this dish")
