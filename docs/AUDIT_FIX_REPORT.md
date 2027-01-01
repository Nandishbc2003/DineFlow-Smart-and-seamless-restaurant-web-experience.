# Audit Fix Report: Buttons, Backend, Neumorphism

Date: 2027-01-01

## User complaint

Buttons not working, backend not working in deployed Streamlit app.
Secret keys excluded. Every other feature must work.
Neumorphism effect standard required.

## Root cause audit

| Aspect | Finding | Fix |
| --- | --- | --- |
| Local backend engine | 69 of 69 API checks passed in Node audit | Kept engine, hardened storage |
| Browser storage | Unguarded localStorage/sessionStorage could throw in Streamlit iframe and kill app boot | Safe storage wrapper with memory fallback in app.js, api.js, local_api.js |
| Hash navigation | Fragment links inside Streamlit srcdoc can reload or ignore same-page clicks | Click delegation for every #/ link, preventDefault, direct route on same hash |
| Inline buttons | Handler functions relied only on global function declarations | Every handler exported explicitly on window |
| Button types | Generated buttons had no type, form buttons could submit/reload | type=button for actions, type=submit only for real forms |
| Catalogue load | One API failure left empty menu and dead-feeling pages | Embedded seed fallback renders menu, categories, coupons, settings |
| API adapter missing | If adapter script failed, app had no API object | Emergency seed API fallback plus backend status pill |
| Clipboard/confirm | Clipboard and confirm can be blocked in iframe | copyCoupon fallback, safeConfirm fallback |
| Admin actions | Errors were silent promise failures | Try/catch with toast on advance, stock, availability, settings |
| Streamlit bundle | Replacement assumed exact tags, large images, old DB version | Verified injection with fallback, script-tag escaping, fast image default, DB v2 |
| Design | Flat cards, no neumorphism standard | Full Soft UI neumorphism system in styles.css |

## Feature audit checklist

- Navigation: home, menu, offers, reserve, locations, gallery, AI Lab, about, admin, backend
- Header: theme, account, cart drawer, mobile burger, backend status pill
- Menu: search, category, sort, veg, bestseller, spicy filters
- Product: portion, add-ons, quantity, add to cart, wishlist
- Cart: quantity plus/minus, remove, drawer, checkout link
- Checkout: coupon, points, fulfilment, summary, COD, UPI sandbox, card sandbox, netbanking sandbox
- Tracking: code search, live stage, cancel order
- Auth: login, register, logout, profile, order history, wishlist
- Reservations: outlet, date, time, seats left, book, cancel
- Reviews: list, publish
- Blog: list, detail
- Forms: careers, franchise, contact
- Loyalty: points, tier, ledger
- Admin: dashboard, kitchen board advance status, inventory adjust, availability toggle, customers, notifications, settings save
- Backend console: health, docs, endpoint test buttons, event feed
- AI Lab: recommend, combo, forecast, sentiment, chat, churn, CEO brief, 50 feature catalogue

## Secret-key boundary

Works without secrets: everything above in Streamlit local backend mode.

Needs secrets only later: live Razorpay charging, real deployed backend URL,
WhatsApp/email/SMS providers, production database credentials.

## Neumorphism standard applied

- Surface colour equals background colour
- Light shadow top-left, dark shadow bottom-right
- Inputs and pressed buttons use inset shadows
- Cards, panels, KPI, drawer, modal, nav, mobile nav, footer use Soft UI depth
- Dark mode uses dark neumorphism shadows
- Focus ring kept for accessibility
- Reduced-motion rule retained
