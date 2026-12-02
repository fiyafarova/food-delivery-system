from django.contrib import admin

from .models import TemporaryPassword


@admin.register(TemporaryPassword)
class TemporaryPasswordAdmin(admin.ModelAdmin):
    """Who still has to change the temporary password given by a manager or admin."""

    list_display = ("user", "created_by", "created_at")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)
