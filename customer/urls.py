from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from . import cart_views, views
from .reorder import repeat_order
from .promotions import preview_promo
from .cards import select_card
from .cancellation import cancel_order
from .budget import budget_meals

app_name = "customer"

urlpatterns = [
    path("order/<int:order_id>/repeat/", repeat_order, name="repeat_order"),
    path("checkout/promo/", preview_promo, name="preview_promo"),
    path("checkout/card/", select_card, name="select_card"),
    path("budget/", budget_meals, name="budget"),
    path("", RedirectView.as_view(pattern_name="customer:menu", permanent=False)),
    path("menu/", views.menu, name="menu"),

    # Cart
    path("cart/", cart_views.cart_page, name="cart"),
    path("cart/add/", cart_views.cart_add, name="cart_add"),
    path("cart/update/", cart_views.cart_update, name="cart_update"),
    path("cart/remove/", cart_views.cart_remove, name="cart_remove"),
    path("cart/clear/", cart_views.cart_clear, name="cart_clear"),

    # Checkout and orders
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:order_id>/cancel/", cancel_order, name="cancel_order"),
    path("order/<int:order_id>/", views.order_status, name="order_status"),
    path(
        "order/<int:order_id>/review/<int:food_item_id>/",
        views.submit_review,
        name="submit_review",
    ),

    # Other pages
    path("favorites/", views.favorites, name="favorites"),
    path("profile/", views.profile, name="profile"),

    # Authentication
    path("login/", auth_views.LoginView.as_view(
        template_name="customer/login.html",
        redirect_authenticated_user=True,
    ), name="login"),
    path("register/", views.register, name="register"),
    path("logout/", auth_views.LogoutView.as_view(
        next_page="customer:menu"
    ), name="logout"),
]