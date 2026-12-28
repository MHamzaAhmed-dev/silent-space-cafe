# 06 — Admin Dashboard

## Access Control
- Custom staff portal at `/staff/` (sign in at `/staff/login/`).
- Protected by `staff_portal/access.py` (`is_active`, `is_staff`, model-level permissions, and `never_cache`).
- Standard Django Admin remains available at `/admin/`.

## Live Database-Driven Overview KPIs
- New (`received`) orders waiting for attention
- In progress (`preparing`) orders
- Completed orders, today's order count, and total order count
- Today's **paid** sales and total **paid** sales (explicitly excludes unpaid/COD orders)
- Available vs. total menu items
- Reservations & failed email notification alerts

## Live Order Queue (`/staff/orders/`)
- Auto-polls every **8 seconds** while idle and visible; pauses when the tab is hidden or a form/row is focused.
- Displays last-updated timestamp and manual **Refresh queue** button.
- Filter by status, fulfilment type, payment status, or search by reference/location.
- All status transitions validated server-side via `orders/services.py:TRANSITIONS`.
