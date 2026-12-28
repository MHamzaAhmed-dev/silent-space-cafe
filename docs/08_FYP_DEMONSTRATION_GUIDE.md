# 08 — FYP Live Demonstration Guide

## Pre-Presentation Checklist (10 minutes before demo)
1. Open the Supabase Dashboard and confirm the project is **Active** (free-tier projects pause after 7 days of inactivity — click **Restore** if paused).
2. Visit `/health/` and confirm `{"status": "ok", "database": "ok"}`.
3. Open **Browser B (Admin / Staff)**: sign in at `/staff/login/` and open `/staff/orders/`.
4. Open **Browser A (Customer)**: open `/` on desktop or phone.

## Step-by-Step Two-Browser Demonstration
1. **Browser B (Admin):** Note the current order count and paid sales on `/staff/` and keep `/staff/orders/` visible.
2. **Browser A (Customer):** Open `/menu/`, select a coffee (e.g., *Rose Latte*), and click **Buy now** (or **+** to add to bag).
3. Go to `/orders/bag/` — verify quantity controls, server-calculated PKR subtotal, and delivery/pickup toggle.
4. Enter synthetic customer details, select payment method, and click **Place order**.
5. Verify the order confirmation / tracking page (`/orders/receipt/<reference>/`) displays the unique UUID reference, itemized lines, PKR total, and 4-step visual progress tracker.
6. **Browser B (Admin):** Within ~8 seconds, the new order appears automatically on `/staff/orders/` (or click **Refresh queue**).
7. Open the order detail in Browser B and click **Start preparing** → then **Mark ready for pickup** (or **Mark out for delivery**) → then **Mark collected / delivered / completed**.
8. **Browser A (Customer):** Watch the tracking page automatically update within ~8 seconds without refreshing!
9. Refresh both browsers to prove persistence in Supabase PostgreSQL.
