from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomerProfile, DeliveryAddress, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Role', {'fields': ('role',)}),)
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = UserAdmin.list_filter + ('role',)


class DeliveryAddressInline(admin.TabularInline):
    model = DeliveryAddress
    extra = 0


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'address', 'updated_at')
    search_fields = ('user__username', 'phone', 'address')
    inlines = [DeliveryAddressInline]
