from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import (
    Customer,
    Delivery,
    FoodOrder,
    FoodReview,
    OrderItem,
    Payment,
    Promo,
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("customer_id", "name", "phone", "address", "user")
    search_fields = ("name", "phone", "user__username")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    fields = ("food_item", "quantity", "unit_price")
    extra = 0


@admin.register(FoodOrder)
class FoodOrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_id",
        "customer",
        "restaurant",
        "order_date",
        "status",
        "total_amount",
        "promo_code",
    )
    list_filter = ("status", "restaurant", "order_date")
    search_fields = ("order_id", "customer__name", "customer__phone", "promo_code")
    date_hierarchy = "order_date"
    list_select_related = ("customer", "restaurant")
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order_item_id",
        "order",
        "food_item",
        "quantity",
        "unit_price",
    )
    search_fields = ("order__order_id", "food_item__name")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "payment_id",
        "order",
        "amount",
        "payment_method",
        "payment_status",
        "payment_date",
    )
    list_filter = ("payment_method", "payment_status")
    search_fields = ("order__order_id",)


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = (
        "delivery_id",
        "order",
        "courier",
        "delivery_status",
        "created_at",
        "picked_up_at",
        "delivered_at",
    )
    list_filter = ("delivery_status",)
    search_fields = ("courier_name", "courier__username", "delivery_address", "order__order_id")

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # Only accounts with the courier role can be chosen as the courier
        if db_field.name == "courier":
            User = get_user_model()
            kwargs["queryset"] = User.objects.filter(role=User.Role.COURIER, is_active=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Promo)
class PromoAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_type", "discount_value", "is_active", "valid_from", "valid_until")
    list_filter = ("is_active", "discount_type")
    list_editable = ("is_active",)
    search_fields = ("code",)


@admin.register(FoodReview)
class FoodReviewAdmin(admin.ModelAdmin):
    list_display = ("review_id", "food_item", "restaurant", "customer", "rating", "created_at")
    list_filter = ("rating", "food_item__restaurant", "created_at")
    search_fields = ("food_item__name", "customer__name", "comment")
    list_select_related = ("food_item__restaurant", "customer")
    readonly_fields = ("created_at", "updated_at")

    @admin.display(description="Restaurant", ordering="food_item__restaurant__name")
    def restaurant(self, review):
        return review.food_item.restaurant
