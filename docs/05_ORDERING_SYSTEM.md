# 05 — Ordering System

## Customer Flows
- **Browse Menu** (`/menu/`): Database-driven `MenuItem` catalogue with prices in PKR and availability gating.
- **Add to Bag** (`POST /orders/bag/<pk>/add/`): Session-backed DB cart (`orders.bag`); server reprices on every request.
- **Buy Now** (`POST /orders/bag/<pk>/buy/`): Adds the item without deleting unrelated bag items and redirects directly to checkout/bag.
- **Checkout** (`/orders/bag/` for delivery/pickup, `/orders/checkout/` for dine-in QR):
  - Signed quote + unique `submission_key` UUID prevents duplicate submissions, double-clicks, and price tampering.
  - `transaction.atomic()` commits `DineInOrder` + `OrderLine` snapshots + notification together or rolls back completely.
- **Order Tracking** (`/orders/receipt/<uuid:reference>/`):
  - Visual 4-step progress tracker (`Order Placed` → `Preparing` → `Ready / Out for Delivery` → `Completed`).
  - Lightweight 8-second auto-refresh polling against non-sensitive JSON endpoint `/orders/receipt/<uuid:reference>/status/`.
  - Pauses automatically when tab is hidden or order is completed.
