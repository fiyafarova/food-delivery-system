from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "BiteBox administration"
admin.site.site_title = "BiteBox admin"
admin.site.index_title = "Restaurants, orders, couriers and promo codes"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),  # language switcher (set_language)
    path("api/", include("accounts.urls")),     # REST API: auth + profile
    path("api/", include("restaurants.urls")),  # REST API: restaurants, categories, foods, search
    path("staff/", include("staff.urls")),
    path("core/", include("core.urls")),        # JSON API: cart, orders, payments, delivery
    path("", include("customer.urls")),
]
