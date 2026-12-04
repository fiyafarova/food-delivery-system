# Demo data (seed)

The demo data is created by two Django commands, so it always matches the current tables.
Both are safe to run again: existing rows are reused, nothing is duplicated.
Run them from the `src/` folder (`cd src`) after `python manage.py migrate` on a local database.

```bash
python manage.py seed_demo          # restaurants, dishes, customers, orders
python manage.py create_demo_users  # demo accounts for every role
```

Code: `src/core/management/commands/seed_demo.py` and `src/staff/management/commands/create_demo_users.py`.

## What `seed_demo` creates

Restaurants (owner: `owner_demo`), 11 dishes:

| Restaurant | Cuisine | Dishes |
|---|---|---|
| Casa Pizza | Pizza | Margherita Pizza 2500, Chicken Caesar Salad 1900, Tiramisu 1500 (not available), Cola 600 |
| Urban Burger | Burgers | Cheeseburger 1800, French Fries 900, Cola 600 |
| Dastarkhan | Kazakh | Beshbarmak 3200, Lagman 2100, Samsa 700, Black Tea 400 |

4 customers (Aigerim, Dias, Madina, Alikhan; addresses in Almaty) and 4 orders:

| Order | Restaurant | Status | Items | Total |
|---|---|---|---|---|
| 1 | Casa Pizza | Delivered | 2 x Margherita Pizza, 2 x Cola | 6200 |
| 2 | Dastarkhan | Preparing | Beshbarmak, 2 x Black Tea | 4000 |
| 3 | Urban Burger | Placed | Cheeseburger, French Fries, Cola | 3300 |
| 4 | Dastarkhan | Cancelled | Lagman | 2100 |

## Promo codes

Created by the migration `src/core/migrations/0009_seed_checkout_promos.py` (no command needed):
BITE5, BITE10, LUNCH15, TASTY20, BITE25 (5-25 % off).

## Demo accounts (`create_demo_users`)

| Username | Role |
|---|---|
| customer_demo, customer2_demo | customer |
| staff_demo, staff2_demo | restaurant employee |
| owner_demo | manager (owner of the 3 restaurants) |
| courier_demo, courier2_demo | courier (`courier_demo` gets order 2) |
| admin_demo | administrator |

The password for all demo accounts is in the main README. These are demo accounts only, no real users.
Do not run these commands on the shared Supabase database.