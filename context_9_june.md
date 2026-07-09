# Way2Protein — Project Context (July 2026)

Handoff document for continuing development in a vibe-coder IDE. Read this before making changes.

---

## Project summary

**Way2Protein** is a Django full-stack e-commerce site selling high-protein chapati atta. Single product shop, custom admin portal (not Django admin for operations), coupon system, delivery locations, orders management, and **Razorpay test-mode payments**.

- **Company:** Lealabs Private Limited
- **Product:** WAY2PROTEIN High Protein CHAPATI | 4x Protein in Every Chapati
- **Unit price:** ₹150 (constant `PRODUCT_UNIT_PRICE` in `core/views.py`)
- **Quantity limits:** 1–10 per order

---

## Dev environment

```bash
conda activate fun_projects
# Python: /Users/abinbenny/miniconda3/envs/fun_projects/bin/python

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
# → http://127.0.0.1:8000/
```

**Dependencies:** Django 5.x, Pillow, python-dotenv, whitenoise, razorpay

**Secrets:** Copy `.env.example` → `.env` (gitignored). Never commit `.env`.

```env
RAZORPAY_KEY_ID=rzp_test_...
RAZORPAY_KEY_SECRET=...
RAZORPAY_WEBHOOK_SECRET=   # optional, not wired yet
```

Loaded in `way2protein/settings.py`. **Never pass `RAZORPAY_KEY_SECRET` to templates or JS.**

---

## Brand colors

| Token | Hex | Use |
|-------|-----|-----|
| Cyan | `#00AEEF` | Primary brand, links, Razorpay theme |
| Navy | `#1A365D` | Headings, buttons secondary |
| Gold | `#FFCC00` | Buy Now / primary CTA |
| Charcoal | `#1C1C1C` | Body text |
| White | `#FFFFFF` | Backgrounds |
| Soft gray | `#F7F9FA` | Section backgrounds |

CSS variables in `static/css/main.css` (`--color-cyan`, etc.).

---

## URL map (`core/urls.py`)

### Public

| URL | View | Name |
|-----|------|------|
| `/` | shop | `home` |
| `/shop/` | shop | `shop` |
| `/landing/` | home (landing page) | `landing` |
| `/checkout/` | checkout | `checkout` |
| `/checkout/payment/<order_number>/` | checkout_payment | `checkout_payment` |
| `/payment/verify/` | payment_verify (POST JSON) | `payment_verify` |
| `/order/<order_number>/confirmation/` | order_confirmation | `order_confirmation` |
| `/api/apply-coupon/` | apply_coupon (POST JSON) | `apply_coupon` |

### Custom admin (session auth, hardcoded — not production-safe)

| URL | Purpose |
|-----|---------|
| `/admin-login/` | Login |
| `/admin-portal/` | Dashboard (`?section=orders\|coupons\|delivery_locations`) |
| `/admin-logout/` | POST logout (flushes session) |
| `/admin-portal/orders/<id>/status/` | Update order status |
| `/admin-portal/orders/<id>/history/` | JSON status history |
| `/admin-portal/coupons/...` | CRUD + status + expiry |
| `/admin-portal/delivery-locations/...` | CRUD + status |

**Admin credentials (hardcoded in `core/views.py`):**
- Email: `lealabspvtltd@gmail.com`
- Password: `123456`
- Session key: `is_custom_admin_authenticated`

---

## Project structure

```
way2protein/           Django settings, root urls
core/
  models.py            Coupon, Order, OrderStatusHistory, DeliveryLocation
  views.py             All views (~1100 lines)
  urls.py              App URL routes
  razorpay_utils.py    Razorpay client, create order, verify signature
  middleware.py        AdminNoCacheMiddleware (no-cache headers)
  migrations/          Through 0010_order_razorpay_order_id
templates/
  base.html
  core/shop.html, checkout.html, checkout_payment.html, order_confirmation.html
  core/admin_portal.html, admin_login.html
  core/partials/       _shop.html, _header.html, _footer.html, sections...
static/
  css/sections/        Per-section CSS + admin-dashboard.css
  js/                  shop.js, checkout.js, checkout-payment.js, admin-dashboard.js
```

Templates use Django `{% %}` / `{{ }}` syntax. Static via `{% load static %}`.

---

## Shop page (`/`)

**Template:** `templates/core/shop.html` → partial `_shop.html`

**Layout:**
- Product gallery (desktop thumbs + mobile swipe)
- Price ₹150, qty selector, coupon card (above purchase controls)
- Single **Buy Now** button (yellow `#FFCC00`) — Add to Cart removed
- Mobile sticky bar with qty + Buy Now
- Sections: MillD difference, roti breakdown, ingredients, protein upgrade, reviews, FAQ

**Navbar** (`_header.html`): The Science (`#science`), FAQ (`#faq`), Contact (`#contact`). Account link is placeholder `#account`.

**Footer** (`_footer.html`): Contact card (address, phone, email), HELP column only.

**JS:** `static/js/shop.js`
- Gallery, qty sync, coupon apply via `/api/apply-coupon/`
- Buy Now → `/checkout/?quantity=X&coupon=CODE` (optional coupon)

---

## Checkout & payment flow (Razorpay)

### Step 1 — Checkout form (`GET/POST /checkout/`)

Collects:
- Full name
- Phone (+91 prefix UI, 10 digits stored as `+91 XXXXX XXXXX`)
- Email
- Delivery location (dropdown from active `DeliveryLocation` rows)

On valid POST:
1. Creates `Order` with `status=pending`, `transaction_id=PENDING-{order_number}`
2. Calls Razorpay API to create order (`amount` in **paise**)
3. Saves `razorpay_order_id` on order
4. Redirects to payment page

If Razorpay fails → deletes pending order, shows error.

**Checkout page has no navbar** (empty `site_header` block).

### Step 2 — Payment page (`/checkout/payment/<order_number>/`)

**Template:** `checkout_payment.html`  
**JS:** `checkout-payment.js` + `https://checkout.razorpay.com/v1/checkout.js`

- Shows delivery details + order summary
- **Pay ₹X** opens Razorpay popup with key, order_id, amount, prefill
- On success → POST JSON to `/payment/verify/` with CSRF

### Step 3 — Payment verify (`POST /payment/verify/`)

**Body JSON:**
```json
{
  "order_number": "W2P-1007",
  "razorpay_order_id": "order_...",
  "razorpay_payment_id": "pay_...",
  "razorpay_signature": "..."
}
```

**Logic (`payment_verify` + `confirm_order_payment`):**
1. Match `razorpay_order_id` to DB order
2. `client.utility.verify_payment_signature(...)` via `core/razorpay_utils.py`
3. On success: `transaction_id` = payment_id, `status` = `confirmed`, `OrderStatusHistory` entry
4. Atomic `select_for_update()` — idempotent if already confirmed with same payment_id
5. Returns `{ success: true, redirect_url: "/order/W2P-.../confirmation/" }`

**On failure:** order stays `pending`, no DB payment changes.

### Step 4 — Confirmation (`/order/<order_number>/confirmation/`)

Only accessible if order is not `pending`. Pending orders redirect back to payment page.

### Razorpay test card

- Card: `4111 1111 1111 1111`
- Any future expiry, any CVV

### Known gotcha

If `NoReverseMatch: payment_verify` after adding URLs → **restart `runserver`** (autoreload sometimes misses new routes).

---

## Data models (`core/models.py`)

### Coupon
- `code`, `discount_type` (percent/fixed), `discount_value`, `is_active`
- `valid_from`, `valid_until` (optional expiry)
- `min_order_value` (₹; admin UI uses qty × unit price)
- `Coupon.get_valid_coupon(code)`, `calculate_discount(subtotal)`

### Order
- `order_number` (W2P-1001…), `transaction_id` (pending placeholder or Razorpay payment_id)
- `razorpay_order_id`
- Customer: name, email, phone, `location`
- Pricing: quantity, unit_price, subtotal, discount, total, coupon FK
- `status`: pending | confirmed | shipped | delivered | cancelled | refund

### OrderStatusHistory
- Tracks status changes with note + timestamp (admin modal + auto on payment confirm)

### DeliveryLocation
- `name`, `is_active`
- Seeded examples: Fitness4Ever Kakkanad, PowerHouse Gym Edappally, etc. (`0008` migration)
- Checkout dropdown uses **active** locations only
- Admin can create/edit/delete/toggle status

---

## Custom admin portal

**Files:** `admin_portal.html`, `admin-dashboard.css`, `admin-dashboard.js`

**Sections** (sidebar, `?section=` query param):

### Orders
- Filters: status, date range, search (order #, transaction ID, customer, phone, location, coupon, status)
- Pagination: 10/30/50/100 per page, prev/next at bottom
- Columns: Order, Transaction ID, Customer, Delivery Location, Qty, Total, Coupon, Status, Date
- Pencil: edit status (modal + note + history)
- History button → JSON modal

### Coupon codes
- Create modal: code, discount type/value, min order qty (+/−), optional expiry date
- Table: code, discounts, min order, status (pencil toggle), valid until (pencil edit/remove expiry), created, delete
- Search + filters (status, date range)
- No “active” checkbox on create — defaults `is_active=True`

### Delivery locations
- Table: name, status (pencil), delete
- Create modal, search bar
- View orders link filters orders by location

**Security:**
- Logout uses `session.flush()`
- `AdminNoCacheMiddleware` + no-cache meta on admin pages
- `admin-dashboard.js` reloads on bfcache `pageshow` to block back-button after logout

---

## Key constants (`core/views.py`)

```python
PRODUCT_UNIT_PRICE = 150
PRODUCT_NAME = 'WAY2PROTEIN High Protein CHAPATI | 4x Protein in Every Chapati'
ADMIN_LOGIN_EMAIL = 'lealabspvtltd@gmail.com'
ADMIN_LOGIN_PASSWORD = '123456'
ORDERS_PER_PAGE = 30
ORDERS_PER_PAGE_CHOICES = (10, 30, 50, 100)
```

Helper functions: `calculate_order_pricing`, `generate_order_number`, `normalize_customer_phone`, `confirm_order_payment`, etc.

---

## Razorpay module (`core/razorpay_utils.py`)

| Function | Purpose |
|----------|---------|
| `get_razorpay_client()` | Client from settings |
| `create_razorpay_order(amount_paise, receipt, notes)` | Server-side order create |
| `verify_payment_signature(...)` | Raises `RazorpaySignatureError` on failure |

Exceptions: `RazorpayConfigError`, `RazorpayOrderError`, `RazorpaySignatureError`

---

## What's DONE

- [x] Shop page with gallery, coupon, Buy Now
- [x] Checkout form (name, +91 phone, email, server-fetched locations)
- [x] Razorpay credentials in settings + `.env`
- [x] Pending order + Razorpay order creation
- [x] Payment page with Razorpay Checkout JS
- [x] Payment signature verification + order confirmation
- [x] Custom admin: orders, coupons, delivery locations
- [x] Coupon expiry create/edit
- [x] Orders pagination
- [x] Admin logout / back-button protection

---

## What's NOT done (good next tasks)

- [ ] **Razorpay webhooks** (`RAZORPAY_WEBHOOK_SECRET` in settings, unused) — backup if user closes browser after pay
- [ ] **Dedicated `razorpay_payment_id` / `payment_status` fields** on Order (currently payment_id stored in `transaction_id`)
- [ ] **Email notifications** on order confirmation
- [ ] **Production hardening:** real admin auth, `ALLOWED_HOSTS`, `DEBUG=False`, live Razorpay keys
- [ ] **Account** nav link is placeholder
- [ ] **Cancel/abandon** stale pending orders
- [ ] **Django admin** (`/admin/`) exists but ops use custom portal

---

## Git / workflow notes

- User prefers **no commits unless explicitly asked**
- `.env` is gitignored; use `.env.example` for templates
- Migrations through `0010_order_razorpay_order_id` — run `migrate` on fresh clone

---

## Quick debug checklist

| Issue | Check |
|-------|-------|
| Payment page 500 | Restart runserver; verify `payment_verify` in `urls.py` |
| Razorpay order fails | `.env` keys, amount > 0, test mode keys |
| No delivery locations | Admin → Delivery Locations → create/activate |
| Coupon not applying | Active, not expired, min order value met |
| Order stuck pending | Complete payment or verify signature logs |

---

## File touch map (common edits)

| Task | Files |
|------|-------|
| Shop UI | `partials/_shop.html`, `static/css/sections/shop.css`, `static/js/shop.js` |
| Checkout | `checkout.html`, `checkout.js`, `views.checkout` |
| Payment | `checkout_payment.html`, `checkout-payment.js`, `views.payment_verify` |
| Razorpay backend | `razorpay_utils.py`, `settings.py` |
| Admin orders | `admin_portal.html`, `admin-dashboard.js`, `views.admin_portal` |
| New model field | `models.py` → `makemigrations` → `migrate` |
| New route | `core/urls.py` + view in `views.py` |

---

*Last updated: July 2026 — reflects Razorpay integration steps 1–4 complete, webhooks pending.*
