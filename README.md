# Food Delivery System (BiteBox)

| | |
|---|---|
| Course | Basics of Information Systems (KBTU) |
| Lecture | Friday 9:00-12:00 |
| Group | Team 3, Food Delivery System |
| Team | Team 3 |
| Project | Food Delivery System (BiteBox) |

## Team

| Student ID | GitHub | My contribution |
|---|---|---|
| 24B032004 | [fiyafarova](https://github.com/fiyafarova) | Project skeleton, merging the team branches, staff pages (orders, status, menu availability), staff login and roles, registration of employees, managers and couriers, courier role and delivery flow, admin panel |
| 24B030056 | [aksunkar77](https://github.com/aksunkar77) | Order models and JSON API (cart, orders, payments, delivery), promo codes, food reviews, courier API |
| 24B031707 | [beloussova-d](https://github.com/beloussova-d) | Database design, SQL scripts (schema, total trigger, `order_summary` view, PostgreSQL roles), shared Supabase database, ER diagram |
| 24B032068 | [Dilnaz-tdg](https://github.com/Dilnaz-tdg) | Customer pages: menu, cart, checkout, order status, favorites, budget meal picker, translations |
| 24B031805 | [Sayazhankk](https://github.com/Sayazhankk) | Custom user model, registration and JWT API, restaurants, categories and dishes, search API |

## What the system does

BiteBox connects three sides of a delivery: customers, restaurants and couriers.
A customer picks a restaurant, adds dishes to the cart, pays (cash or card, with a promo code if they have one) and follows the order status.
Restaurant staff see their restaurant's orders and move them from Placed to Preparing; the manager assigns a courier.
The courier marks the order "Picked up" and then "Delivered", which closes it.
An administrator registers managers and couriers and manages all data in the admin panel.

Stack: Python 3.12+, Django 6, Django REST Framework (JWT), PostgreSQL 16 (Docker locally, Supabase for the shared database), Django templates + Bootstrap 5.

## Demo components

| Component | Status | Where |
|---|---|---|
| 5+ functions | Works | 1. registration and login with roles (customer, employee, manager, courier, admin); 2. menu, cart and checkout; 3. payment with promo codes; 4. order tracking for the customer; 5. order processing for restaurant staff; 6. courier assignment and delivery; 7. favorites and the budget meal picker; 8. food reviews: a customer rates dishes from a delivered order from 1 to 5 stars, with an optional comment |
| Multi-language | Works (English, Russian) | language switcher in the header, `src/locale/ru/`, `LANGUAGES` in `src/config/settings.py` |
| Search | Works | search of restaurants and dishes on the menu page; API `/api/search/?q=pizza` (`src/restaurants/views.py`) |
| Admin panel | Works | `/admin/` (log in as `admin_demo`): users and roles, restaurants with their menus, dishes, orders with their items, payments, deliveries, promo codes; search and filters on every list. Staff pages `/staff/managers/` and `/staff/couriers/` for registering accounts |

Project documents (aim, objectives, competitors, SWOT, use-case and ER diagrams) are in [`docs/`](docs/).
How we used AI is in [`AI_USAGE.md`](AI_USAGE.md).

**Requires Python 3.12 or newer** (check with `python3 --version`).

## Run locally

Needs: Python 3.12+, Docker Desktop (running).

```bash
# 1. Start PostgreSQL 16 in Docker
docker compose up -d

# 2. Virtual environment + packages (only the first time)
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Go to the code folder (all manage.py commands run from src/)
cd src

# 4. Create the tables (schema "food_delivery") and the group "Restaurant staff"
python manage.py migrate

# 5. Demo data: 3 restaurants, 11 dishes, 4 customers, 4 orders (safe to run again)
python manage.py seed_demo

# 6. Demo accounts for every role (see "Demo accounts" below), password: BiteBox-demo-2026
python manage.py create_demo_users

# 7. Start the server
python manage.py runserver
```

Optional, the SQL script on top of the same tables (total trigger, `order_summary` view, PostgreSQL roles), run after `migrate` from the repository root:

```bash
docker exec -i fooddelivery-db psql -U fooddelivery -d fooddelivery < database/food_delivery_database.sql
```

Run the tests (in `src/`): `python manage.py test`

> If `migrate` fails with `InconsistentMigrationHistory ... accounts.0001_initial`, your local
> database was created before the custom `accounts.User` model. Reset the local Docker database
> (this deletes its data), from the repository root: `docker compose down -v && docker compose up -d && cd src && python manage.py migrate`.

## Pages

| Address | What | Who can open it |
|---|---|---|
| http://127.0.0.1:8000/ | customer menu | everyone |
| http://127.0.0.1:8000/register/ | customer sign-up | everyone |
| http://127.0.0.1:8000/login/ | customer login | everyone |
| http://127.0.0.1:8000/profile/?tab=orders | my order history → order page `/order/<id>/` | the customer who placed the order |
| http://127.0.0.1:8000/staff/login/ | staff login | everyone |
| http://127.0.0.1:8000/staff/team/ | register / remove employees | managers (owners), admins |
| http://127.0.0.1:8000/staff/managers/ | register managers with a restaurant | admins |
| http://127.0.0.1:8000/staff/password/ | change password | every logged-in user |
| http://127.0.0.1:8000/staff/orders/ | orders, status change, menu availability, assign a courier (managers) | employee, owner, admin |
| http://127.0.0.1:8000/staff/courier/ | my deliveries: "Picked up", "Delivered" | couriers |
| http://127.0.0.1:8000/staff/couriers/ | register couriers | admins |
| http://127.0.0.1:8000/admin/ | Django admin (users, roles, data) | admin only |
| http://127.0.0.1:8000/api/ | REST API: accounts, restaurants (see below) | depends on the endpoint |
| http://127.0.0.1:8000/core/ | JSON API: cart, orders, payments, delivery (`src/core/urls.py`) | see "Who sees which order" |

## Restaurants, dishes and orders

- Dishes live in **`restaurants.FoodItem`** (one table for the customer menu, cart, orders and staff pages).
- **One order = one restaurant.** The cart only accepts dishes from one restaurant: adding a dish from
  another restaurant asks to replace the cart (HTTP 409 in the API, `"replace": true` to confirm).
  `FoodOrder.restaurant` stores the restaurant; an order line with a dish from another restaurant is rejected.
- There is one cart for the site (`src/customer/cart.py`); the `/core/cart/...` API uses the same cart.
- **Staff see only their restaurants:** employees see restaurants where they are in *Restaurant → staff*
  (set in `/admin/`), owners see their own restaurants, admins see all.

Card payments are simulated: selecting a saved card creates a Paid payment record without charging any money. Cash payments remain Pending until collection.

## Who sees which order

- `Customer.user` links the customer (orders) to the site account. The `Customer` is created on the
  first order from the phone/address sent with the order or saved in the profile. A phone that already
  belongs to another customer is **not** linked (otherwise anyone could read someone else's orders).
- A customer sees only their own orders: profile → *Order history*, `/order/<id>/`, `GET /core/orders/mine/`.
  Someone else's order → 404; not logged in → login page (website) or 401 (API).
- Placing an order (`POST /core/orders/create/`) needs a logged-in customer.
- Changing order status, payment status and delivery: only staff / owner / admin of the order's restaurant.

## Couriers and delivery

| Step | Who | Where | Result |
|---|---|---|---|
| 1. Assign a courier | manager (owner) or admin | staff order page → "Assign courier" | `delivery` row: courier, status **Assigned** |
| 2. Cook | employee / manager | order status → **Preparing** | the courier's "Picked up" button appears |
| 3. Pick up | the courier | `/staff/courier/` → "Picked up" | delivery **Picked Up**, `picked_up_at` |
| 4. Deliver | the courier | `/staff/courier/` → "Delivered" | delivery **Delivered**, `delivered_at`, order **Delivered** |

- A courier can be assigned to a *Placed* or *Preparing* order and changed until the pick-up.
- A courier sees only their own deliveries; someone else's delivery → 404; restaurant pages → 403.
- A cancelled order cannot be picked up or delivered (the courier sees "cancelled").
- If staff set the order to *Delivered* themselves, the delivery is closed too.
- The rules are in `src/core/delivery.py` (one place for the website and the API).
- API: `POST /core/orders/<id>/delivery/` (create), `POST /core/deliveries/<id>/assign/`
  `{"courier_id": ...}` (manager), `POST /core/deliveries/<id>/status/` `{"delivery_status": "Picked Up" | "Delivered"}`
  (the courier or a manager), `GET /core/deliveries/mine/` (courier).

## Demo accounts

Created by `python manage.py create_demo_users` (restaurants and orders by `python manage.py seed_demo`).
**Password for all of them: `BiteBox-demo-2026`** (or the one you pass with `--password`).
⚠️ Local demo only: the command refuses to run when `DEBUG` is off.

| Login | Who | Log in at | Sees / can do |
|---|---|---|---|
| `customer_demo` | Customer Aigerim | `/login/` | own orders #1 (Casa Pizza, 6200) and #4 (Dastarkhan, 2100, cancelled); cart, favorites, profile; `/staff/` → 403 |
| `customer2_demo` | Customer Dias | `/login/` | only own order #2 (Dastarkhan, 4000): shows that customers cannot see each other's orders |
| `staff_demo` | Employee of **Casa Pizza** | `/staff/login/` | orders and menu of Casa Pizza only: change status, dish availability; no "Team" / "Managers" |
| `staff2_demo` | Employee of **Urban Burger + Dastarkhan** | `/staff/login/` | orders and menu of these two restaurants only |
| `owner_demo` | Manager, owner of all 3 demo restaurants | `/staff/login/` | everything an employee can, for all 3 restaurants + "Team": register / remove employees |
| `admin_demo` | Administrator (superuser) | `/staff/login/`, `/admin/` | all restaurants and orders + "Managers": register managers with a restaurant + "Couriers": register couriers + Django admin |
| `courier_demo` | Courier Arman | `/staff/login/` | delivery of order #2 (Dastarkhan, Preparing): "Picked up" → "Delivered" |
| `courier2_demo` | Courier Dana | `/staff/login/` | no deliveries at first: log in as `owner_demo`, open order #3 and assign Dana |

New accounts you create during a demo (customer on `/register/`, employee on "Team", manager on
"Managers", courier on "Couriers") are not in this list: they must change their temporary password first.

## Users, roles and passwords

All users are stored in one table, `accounts_user` (custom model `accounts.User`).

| Role | How the role is stored | Can do |
|---|---|---|
| Customer | `role = "customer"` (default) + linked `Customer` | own orders only; `/staff/` → 403 |
| Employee (restaurant staff) | group **"Restaurant staff"** + *Restaurant → staff* | `/staff/` pages of their restaurants |
| Manager (restaurant owner) | `role = "owner"` | `/staff/` pages of own restaurants, "Team", restaurants and dishes via API |
| Administrator | `role = "admin"` + superuser | everything, including "Managers", "Couriers" and `/admin/` |
| Courier | `role = "courier"` | `/staff/courier/`: only deliveries assigned to them |

- **Registration** — who registers whom:

  | Role | Registered by | Page |
  |---|---|---|
  | Customer | themself | http://127.0.0.1:8000/register/ (or `POST /api/auth/register/`) |
  | Employee | a manager, for one of their restaurants | http://127.0.0.1:8000/staff/team/ |
  | Manager (restaurant owner) | an administrator, together with the restaurant | http://127.0.0.1:8000/staff/managers/ |
  | Courier | an administrator | http://127.0.0.1:8000/staff/couriers/ |

  Nobody can choose their own role: extra fields like `role` or `is_superuser` in a sign-up are ignored.
  Employees, managers and couriers get a **temporary password** and must change it at first login
  (staff pages open "Change password" until they do). Everyone can change the password at
  http://127.0.0.1:8000/staff/password/ (link in the profile and on the orders page).
- **Passwords** are never stored as text: Django saves a salted **PBKDF2-SHA256** hash
  (1 500 000 iterations), e.g. `pbkdf2_sha256$1500000$<salt>$<hash>`. Registration rejects short,
  common and numeric-only passwords.
- **Login**: web pages use a session (`/staff/login/`); the API uses JWT tokens
  (access token 60 min, refresh token 7 days).

### REST API quick check

```bash
# register (always a customer)
curl -X POST http://127.0.0.1:8000/api/auth/register/ -H "Content-Type: application/json" \
     -d '{"username":"anna","email":"anna@example.com","password":"<password>"}'
# login -> {"access": "...", "refresh": "..."}
curl -X POST http://127.0.0.1:8000/api/auth/login/ -H "Content-Type: application/json" \
     -d '{"username":"anna","password":"<password>"}'
# profile (put the access token after Bearer)
curl http://127.0.0.1:8000/api/profile/ -H "Authorization: Bearer <access>"
```

Other endpoints: `/api/auth/token/refresh/`, `/api/auth/change-password/`, `/api/restaurants/`,
`/api/categories/`, `/api/foods/`, `/api/search/?q=pizza`.

## Project structure

| Folder | What it contains |
|---|---|
| `src/config/`, `src/manage.py` | Django settings and URLs; run every `manage.py` command from `src/` |
| `src/core/` | Order models (Customer, FoodOrder, OrderItem, Payment, Delivery) + JSON API, `seed_demo` |
| `src/accounts/`, `src/restaurants/` | Custom User, registration/JWT; Restaurant, Category, **FoodItem (the only dish table)**, search API |
| `database/` | SQL: schema, total trigger, `order_summary` view, PostgreSQL roles |
| `src/customer/` | Client pages: menu, cart, checkout, order status |
| `src/staff/` | Staff pages: orders, order details, menu availability, accounts, couriers |
| `src/templates/` | `base.html` (shared layout and language switcher) + page templates |
| `src/static/vendor/bootstrap/` | Bootstrap stored locally, so the demo works offline |
| `src/locale/` | Translation files (English + Russian) |
| `docs/` | Aim and objectives, competitors, SWOT, use-case, ER and architecture diagrams, screenshots |
| `seed/` | How to load the demo data |

## Team rules

- One branch per feature (`customer-ui`, `staff-ui`, `backend-models`, ...). Do not push directly to `main`.
- Every change goes through a pull request reviewed by one other member.
- Shared files (`src/templates/base.html`, `src/config/settings.py`) are changed only after agreement in the team chat.
- Code you submit must be code you can explain. In the pull request, write what AI generated and what you changed.
