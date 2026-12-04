# Customer UI integration

The changes are based on the current main branch and restore customer tracking,
cancellation, saved card metadata, and adding favorite dishes to the cart.
No existing courier migrations, courier roles, Promo model, or delivery rules are replaced.

## Shared rules

- Customers can cancel only their own Placed orders.
- Staff and the API follow src/core/statuses.py transitions.
- Only Placed → Preparing requires a payment record. Card payments must be Paid;
  Cash payments may remain Pending, matching the existing API rule.
- Cancellation does not require payment. An existing payment becomes Refunded.
- src/core/order_workflow.py handles status checks, row locking and payment updates
  for staff, API and customer cancellation. Delivered still closes the delivery
  through the team's src/core/delivery.py finish function.
- Saved cards contain only a nickname, brand and last four digits. Choosing a
  card is not charging it and does not create a Payment record.

## Promotions

The team's Promo model and create_order discount calculation are retained.
The checkout preview reads active Promo rows, checks validity dates, and uses
server-side cart prices. Order creation validates and recalculates independently.
Both percentage and fixed discounts work. Staff totals include the saved discount.

## New migrations

1. accounts/0006_savedcard depends on the existing courier role migration.
2. core/0008_foodorder_payment_card depends on core/0007 and accounts/0006.
3. core/0009_seed_checkout_promos inserts BITE5 (5%), BITE10 (10%), LUNCH15
   (15%), TASTY20 (20%), BITE25 (25%) if no case-insensitive match exists.
   Existing codes, values and activation settings are never overwritten.
   Rollback deliberately retains promotion records.

The old customer branch's core/0005 and core/0006 migrations are not copied.
Existing migrations are not edited. Review migration application with the team;
this integration does not apply anything to Supabase.

## Validation before merging

Run against PostgreSQL after it is available:

```bash
cd src
python manage.py makemigrations --check --dry-run
python manage.py migrate --plan
python manage.py test --noinput
```

Apply migrations first to a separate local/test database, then manually check:

- Profile cards → checkout selection → order with the selected card.
- Valid, inactive and expired promos; preview and order totals must agree.
- Add/remove quantities after applying a promo.
- Favorite dish → cart; tracking and access to another user's order.
- Customer cancellation without payment and with a payment to refund.
- API and staff: no payment blocks Preparing but permits Cancelled;
  pending Card blocks Preparing, Paid Card and Cash permit it.
- Courier assignment, pickup and delivery still work.

## Validation result

All 164 tests passed on PostgreSQL using a fresh test database and the original
project migrations. The earlier isolated SQLite run also passed 164 tests.
The migration graph has no conflicting leaves, makemigrations reports no model
changes, and the local migration plan is empty. Rendered checkout JavaScript
passed node --check. No existing compiled Russian translations were removed
or changed. Browser interaction remains a manual check.

The existing local Docker database had already applied the old customer-branch
saved-card and discount migrations. Its schema was inspected and backed up before
reconciling the new migration records. The already-existing saved-card table and
payment-card FK were verified rather than created twice. The legacy promo_code
column was aligned with the team's nullable varchar(30), the missing Promo table
was created from the team's migration state, and missing courier migrations were
applied. User, card, order, order-item and delivery row counts were preserved.
This was a local database repair, not a project migration rewrite. No Supabase
or other shared database was changed. Do not blanket-fake migrations elsewhere;
inspect each database's schema first.
