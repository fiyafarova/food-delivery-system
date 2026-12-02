from django.contrib import admin

from .models import Category, FoodItem, Restaurant


class FoodItemInline(admin.TabularInline):
    """The menu of a restaurant, edited on the restaurant page."""

    model = FoodItem
    fields = ("name", "category", "price", "is_available")
    extra = 0


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "city", "cuisine", "is_open", "dish_count")
    list_filter = ("is_open", "city", "cuisine")
    list_editable = ("is_open",)
    search_fields = ("name", "address", "owner__username")
    filter_horizontal = ("staff",)
    inlines = [FoodItemInline]

    @admin.display(description="Dishes")
    def dish_count(self, restaurant):
        return restaurant.food_items.count()


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "category", "price", "is_available")
    list_filter = ("is_available", "restaurant", "category")
    list_editable = ("price", "is_available")
    search_fields = ("name", "description", "restaurant__name")
    list_select_related = ("restaurant", "category")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)
