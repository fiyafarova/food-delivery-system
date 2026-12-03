# Aim and objectives

## Problem and users
People who order food online lose time scrolling through every restaurant menu to find
one dish or one type of food. The main users are customers who want to find a specific
dish or cuisine quickly; restaurant staff and managers are affected indirectly, because
their menus must be easy to find.

## Aim
To build a food delivery website (BiteBox) where a customer can find a restaurant or a
dish and place an order in a few clicks.

## Objectives
1. Customer pages have a search field that finds restaurants and dishes by name; checked
   by typing a known name (e.g. "pizza") and seeing only matching restaurants.
2. Customers can filter restaurants by category (Pizza, Burgers, Sushi); checked by
   clicking each category button and seeing only that cuisine.
3. If nothing is found, the page shows the message "No dishes or restaurants found.";
   checked by searching for a meaningless text.
4. The restaurant and dish data used by search is stored in one table (`FoodItem`) and
   available through `/api/search/?q=`; checked with the demo data (3 restaurants, 11 dishes).
5. All team members' features work together in one demo scenario (search → cart →
   checkout → order status), run without errors before the final.