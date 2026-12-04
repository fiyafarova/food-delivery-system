from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import CustomerProfile, DeliveryAddress
from core.models import FoodOrder, OrderItem
from . import test_saved_cards


class RepeatAndAddressTests(TestCase):
    setUp = test_saved_cards.SavedCardTests.setUp

    def order(self):
        order = FoodOrder.objects.create(customer=self.user.customer, restaurant=self.restaurant, total_amount=1000, status='Delivered')
        OrderItem.objects.create(order=order, food_item=self.dish, quantity=2, unit_price=1000)
        return order

    def test_repeat_uses_current_prices_and_does_not_create_an_order(self):
        order=self.order();self.dish.price=1500;self.dish.save()
        url=reverse('customer:repeat_order',args=[order.pk])
        page=self.client.get(url)
        self.assertFalse(self.client.session.get('cart',{}).get('items'))
        self.assertEqual(page.context['total'],'3 000 ₸')
        self.assertRedirects(self.client.post(url,{'confirmation':page.context['confirmation']}),reverse('customer:cart'))
        self.assertEqual(self.client.session['cart']['items'],{str(self.dish.pk):2})
        self.assertEqual(FoodOrder.objects.count(),1)
        order.refresh_from_db();self.assertEqual(order.total_amount,Decimal(1000))

    def test_cart_requires_confirmation_and_updates_are_rechecked(self):
        order=self.order();url=reverse('customer:repeat_order',args=[order.pk])
        self.client.post(reverse('customer:cart_add'),{'dish_id':self.dish.pk})
        page=self.client.get(url)
        self.assertEqual(self.client.post(url,{'confirmation':page.context['confirmation']}).status_code,409)
        self.assertEqual(self.client.session['cart']['items'][str(self.dish.pk)],1)
        self.dish.price=2000;self.dish.save()
        self.assertEqual(self.client.post(url,{'confirmation':page.context['confirmation'],'replace':'1'}).status_code,409)
        page=self.client.get(url)
        self.assertEqual(self.client.post(url,{'confirmation':page.context['confirmation'],'replace':'1'}).status_code,302)

    def test_unavailable_dishes_and_closed_restaurant_preserve_cart(self):
        order=self.order();url=reverse('customer:repeat_order',args=[order.pk])
        self.client.post(reverse('customer:cart_add'),{'dish_id':self.dish.pk})
        self.dish.is_available=False;self.dish.save()
        page=self.client.get(url);self.assertFalse(page.context['can_repeat'])
        self.client.post(url,{'replace':'1'})
        self.assertEqual(self.client.session['cart']['items'][str(self.dish.pk)],1)
        self.dish.is_available=True;self.dish.save()
        self.restaurant.is_open=False;self.restaurant.save()
        self.assertFalse(self.client.get(url).context['can_repeat'])

    def test_reorder_owner_and_csrf(self):
        order=self.order();url=reverse('customer:repeat_order',args=[order.pk])
        browser=Client(enforce_csrf_checks=True);browser.force_login(self.user)
        self.assertEqual(browser.post(url).status_code,403)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertEqual(self.client.post(url).status_code,404)

    def test_select_owned_address_is_saved_and_manual_entry_still_works(self):
        profile,_=CustomerProfile.objects.get_or_create(user=self.user)
        address=DeliveryAddress.objects.create(profile=profile,city='Almaty',address='Saved street')
        self.client.post(reverse('customer:cart_add'),{'dish_id':self.dish.pk})
        url=reverse('customer:checkout')
        self.assertContains(self.client.get(url),'Saved street')
        self.client.post(url,{'saved_address':str(address.pk),'address':'tampered','phone':'+77010007777'})
        self.assertEqual(self.client.get(url).context['draft']['address'],'Saved street')
        self.assertEqual(self.client.get(url).context['draft']['city'],'Almaty')
        self.client.post(url,{'saved_address':'','address':'Manual street','city':'Astana'})
        self.assertEqual(self.client.get(url).context['draft']['address'],'Manual street')

    def test_address_from_another_account_is_not_shown_or_accepted(self):
        profile,_=CustomerProfile.objects.get_or_create(user=self.other)
        address=DeliveryAddress.objects.create(profile=profile,city='City',address='Private street')
        self.client.post(reverse('customer:cart_add'),{'dish_id':self.dish.pk})
        url=reverse('customer:checkout')
        self.assertNotContains(self.client.get(url),'Private street')
        self.assertEqual(self.client.post(url,{'saved_address':str(address.pk)}).status_code,404)

    def test_primary_profile_address_is_also_available(self):
        profile,_=CustomerProfile.objects.get_or_create(user=self.user)
        profile.city='Almaty';profile.address='Primary street';profile.save()
        self.client.post(reverse('customer:cart_add'),{'dish_id':self.dish.pk})
        page=self.client.get(reverse('customer:checkout'))
        self.assertEqual(page.context['saved_addresses'][0]['id'],'profile')

    def test_pages_in_russian_and_english(self):
        order=self.order()
        for language,label in [('ru','Повторить заказ'),('en','Repeat order')]:
            self.client.cookies['django_language']=language
            self.assertContains(self.client.get(reverse('customer:repeat_order',args=[order.pk])),label)
