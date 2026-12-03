from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                              related_name='restaurants')
    # Employees (group "Restaurant staff") who process this restaurant's orders
    staff = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True,
                                   related_name='staff_restaurants')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    cuisine = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_open = models.BooleanField(default=True)
    opens_at = models.TimeField(null=True, blank=True)
    closes_at = models.TimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
    def __str__(self):
        return self.name

    def is_open_now(self, now=None):
        if not self.is_open:
            return False

        if not (self.opens_at and self.closes_at):
            return True

        from django.utils import timezone
        now = now or timezone.localtime().time()

        if self.opens_at <= self.closes_at:
            return self.opens_at <= now < self.closes_at

        return now >= self.opens_at or now < self.closes_at




class FoodItem(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.PROTECT, related_name='food_items')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='food_items')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.CheckConstraint(condition=models.Q(price__gt=0),
                                   name='restaurants_fooditem_price_positive'),
        ]

    def __str__(self):
        return f'{self.name} - {self.restaurant.name}'
