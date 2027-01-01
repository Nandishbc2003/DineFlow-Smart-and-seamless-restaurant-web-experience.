# API Reference: 72 routes

Base URL: `http://localhost:8000` · Auth: `Authorization: Bearer <JWT>`
(from `/api/auth/login`). Errors: `{"error": {"code": "...", "message": "..."}}`
Live catalogue: `GET /api/docs` · OpenAPI: `GET /api/openapi.json` ·
Real-time stream: `GET /api/events` (Server-Sent Events)

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Health check for Render/Railway/Docker |
| GET | `/api/docs` | Machine-readable API catalogue |
| GET | `/api/openapi.json` | OpenAPI 3.0 description |
| GET | `/api/events/history` | Recent real-time events |
| POST | `/api/auth/register` | Create customer account (+50 welcome points) |
| POST | `/api/auth/login` | Login, returns JWT |
| GET | `/api/auth/me` | Current user from JWT |
| PATCH | `/api/auth/profile` | Update name/phone/address |
| POST | `/api/auth/change-password` | Change password |
| GET | `/api/wishlist` | My wishlist |
| POST | `/api/wishlist` | Add product to wishlist |
| DELETE | `/api/wishlist/{product_id}` | Remove from wishlist |
| GET | `/api/loyalty` | Points, tier and ledger |
| GET | `/api/menu/categories` | Categories with product counts |
| GET | `/api/menu/products` | Search/filter/sort/paginate products |
| GET | `/api/menu/products/{id}` | Product + related + reviews |
| POST | `/api/cart/quote` | Server-side cart pricing (GST, delivery, coupon, points) |
| GET | `/api/coupons` | Active coupons |
| POST | `/api/coupons/validate` | Validate a coupon code |
| POST | `/api/admin/products` | Admin: create product |
| PATCH | `/api/admin/products/{id}` | Admin: edit price/stock/availability |
| DELETE | `/api/admin/products/{id}` | Admin: delete product |
| POST | `/api/orders` | Place order (server-priced, stock deducted, live event) |
| GET | `/api/orders` | My orders (admin/kitchen: all orders) |
| GET | `/api/orders/track/{code}` | Public order tracking by code |
| PATCH | `/api/orders/{code}/status` | Kitchen/admin: advance order stage |
| POST | `/api/orders/{code}/cancel` | Cancel order before dispatch |
| POST | `/api/payments/create` | Create Razorpay/sandbox payment order |
| POST | `/api/payments/verify` | Verify payment signature (HMAC SHA256) |
| POST | `/api/webhooks/razorpay` | Razorpay webhook receiver |
| GET | `/api/outlets` | Outlets + reservation time slots |
| GET | `/api/reservations/availability` | Seats left per slot |
| POST | `/api/reservations` | Book a table (capacity checked) |
| GET | `/api/reservations` | My reservations (admin: all) |
| PATCH | `/api/reservations/{code}` | Admin: seated/completed/no-show |
| POST | `/api/reservations/{code}/cancel` | Cancel reservation |
| GET | `/api/reviews` | Approved reviews + average rating |
| POST | `/api/reviews` | Submit a review |
| PATCH | `/api/admin/reviews/{id}` | Admin: approve/hide/delete review |
| GET | `/api/blog` | Published blog posts |
| GET | `/api/blog/{slug}` | Single blog post |
| POST | `/api/admin/blog` | Admin: publish blog post |
| POST | `/api/contact` | Contact form |
| POST | `/api/newsletter` | Newsletter signup |
| POST | `/api/careers/apply` | Job application |
| POST | `/api/franchise/enquiry` | Franchise enquiry |
| GET | `/api/admin/messages` | Admin: all enquiries |
| PATCH | `/api/admin/messages/{id}` | Admin: mark enquiry done |
| GET | `/api/admin/dashboard` | KPIs, revenue chart data, top products, low stock |
| GET | `/api/admin/customers` | Customers with orders/spend/loyalty |
| GET | `/api/admin/inventory` | Stock levels |
| PATCH | `/api/admin/inventory/{id}` | Adjust stock by delta |
| POST | `/api/admin/coupons` | Create/update coupon |
| DELETE | `/api/admin/coupons/{code}` | Deactivate coupon |
| GET | `/api/settings` | Public site settings |
| PATCH | `/api/admin/settings` | Admin: announcement/fees/GST |
| GET | `/api/admin/notifications` | Admin notification centre |
| PATCH | `/api/admin/notifications/{id}/read` | Mark notification read |
| GET | `/api/admin/audit-log` | Who did what, when |
| GET | `/api/admin/payments` | Payment transactions ledger |
| GET | `/api/events` | Real-time SSE stream (order/reservation/inventory events) |

## Examples

```bash
curl http://localhost:8000/api/health
curl "http://localhost:8000/api/menu/products?search=peri&sort=price_asc"

curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Asha","email":"asha@example.com","password":"secret123"}'

curl -X POST http://localhost:8000/api/cart/quote \
  -H "Content-Type: application/json" \
  -d '{"items":[{"product_id":1,"qty":2}],"coupon":"CRISPY20"}'

curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Asha","phone":"9876543210","address":"Koramangala","payment_method":"cod","items":[{"product_id":1,"qty":2}]}'

curl http://localhost:8000/api/orders/track/CC-2027-XXXXXX

curl -X PATCH http://localhost:8000/api/orders/CC-2027-XXXXXX/status \
  -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" \
  -d '{"status":"preparing"}'

curl -N http://localhost:8000/api/events
```

## Real-time events

`order.created`, `order.status`, `payment.paid`, `reservation.created`,
`reservation.status`, `review.created`, `message.created`, `inventory.low`,
`inventory.updated`, `menu.updated`, `settings.updated`, `connected`


## AI Startup Lab APIs

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/ai/features` | 50 AI startup features catalogue |
| GET | `/api/ai/features/{feature_id}` | One AI feature detail |
| POST | `/api/ai/recommend` | AI dish recommendation |
| POST | `/api/ai/combo` | AI combo builder by budget and people |
| POST | `/api/ai/forecast` | Demand, prep and staff forecast |
| POST | `/api/ai/pricing` | Dynamic pricing guardrail |
| POST | `/api/ai/sentiment` | Review sentiment miner |
| POST | `/api/ai/chat` | AI chat concierge |
| POST | `/api/ai/inventory` | Stockout and reorder predictor |
| POST | `/api/ai/churn` | Churn, winback and LTV predictor |
| GET | `/api/ai/ceo-brief` | AI CEO daily brief |
