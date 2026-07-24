# API Contracts — Pharma Cart Abandonment Mocks

Seven endpoints. All JSON. Two interchangeable backends implement the SAME
contracts: **Beeceptor** (primary, no code — see `beeceptor-setup.md`) and
**Flask** (`flask_fallback/app.py`, PythonAnywhere-ready). Switching backends is a
one-line base-URL change (PRD R4).

`{BASE}` = your mock base URL. Auth: none (mock). Do not send real PII.

> **RinggAI wiring (from Day-1 audit `[dashboard]`):** these endpoints are wired as
> **On-call APIs / Action nodes** (or Pre-call tools). Each has Name · method ·
> `api_url` · Headers/Path/Query/Body/Response/Settings tabs. Map inputs with `@`
> variables. **Extract response fields with `jq`** (e.g. `.cart_value`,
> `.rx_on_file`, `.order_id`). **Timeout defaults to 10s** — the `CART-SLOW` (8s)
> trigger stays under it; raise the node Timeout if you want it to fire a timeout.

> **Deterministic failure triggers** make evals repeatable. They are driven by the
> input values below, so Skill B scenarios can name an exact trigger in
> `mock_api_state`.

| Trigger (input) | Behavior |
|---|---|
| `phone` ends `0000` | `GET /cart` → **404** empty cart |
| `phone` ends `7777` | cart contains a **Schedule-H item** with `rx_on_file:false` (drives Rx-block) |
| `phone` ends `8888` | `GET /order/status` → **already purchased** (`already_purchased:true`, `cart_state:"already_purchased"`) — drives the order-status gate |
| `phone` ends `6666` | `GET /order/status` → `cart_state:"price_changed"` (`already_purchased:false`) |
| `cart_id = "CART-ERR"` (or `phone` ends `5500`) | POST `/order/confirm` → **500** |
| `coupon_code = "EXPIRED10"` | `/coupon/apply` → `valid:false` |
| `cart_id = "CART-SLOW"` | delayed response (Flask fallback; Beeceptor only if plan allows) |

---

## 1. `GET /cart?phone={mobile_number}`

Cart lookup at call start (pre-call or on-call). `abandon_stage` powers the
discovery-brief-driven opener.

**200**
```json
{
  "cart_id": "CART-1001",
  "customer_name": "Anita Sharma",
  "items": [
    { "sku": "SKU-1", "name": "Vitamin D3 60k", "qty": 1, "price": 210, "rx_required": false },
    { "sku": "SKU-3", "name": "Daily Multivitamin", "qty": 1, "price": 280, "rx_required": false }
  ],
  "cart_value": 490,
  "abandoned_at": "2026-07-21T09:12:00+05:30",
  "abandon_stage": "payment_failed"
}
```
`abandon_stage` ∈ `browsing | payment_failed | rx_pending`.
`phone …0000` → **404** `{ "error": "cart_not_found" }`.
`phone …7777` → 200 with a Schedule-H item, `rx_required:true` (see `/rx/status`).

## 2. `POST /coupon/apply` `{ cart_id, coupon_code }`

Recovery incentive.

**200**
```json
{ "valid": true, "discount_pct": 10, "new_total": 441, "message": "10% applied" }
```
`coupon_code = "EXPIRED10"` → `{ "valid": false, "discount_pct": 0, "new_total": 490, "message": "coupon expired" }`.

## 3. `POST /order/confirm` `{ cart_id, delivery_slot }`

Convert on call. **Never call this for a cart with an unverified Rx item.**

**200**
```json
{ "order_id": "ORD-5501", "status": "confirmed", "payment_link": "https://pay.example/ORD-5501", "eta": "Tomorrow, 6-9 PM" }
```
`cart_id = "CART-ERR"` → **500** `{ "error": "internal_error" }`.

## 4. `GET /order/status?phone={mobile_number}`

**Order-status GATE** (pre-call): has this customer's cart already been completed?
Keyed on `phone` so it is injectable on real calls (the web-test form has no phone
field — force mock-side there). Default is a still-open cart so the recovery pitch
proceeds; on error the flow FAILS OPEN (assume not purchased — never tell a caller
their order is placed on an error).

**200 (default — cart still open, phone has no trigger)**
```json
{ "already_purchased": false, "cart_state": "active" }
```
**200 (`phone …8888` — already purchased, gate closes the call warmly)**
```json
{ "already_purchased": true, "cart_state": "already_purchased", "order_id": "ORD-5501", "status": "confirmed" }
```
**200 (`phone …6666` — price changed since abandonment)**
```json
{ "already_purchased": false, "cart_state": "price_changed" }
```
`cart_state` ∈ `active | already_purchased | expired | out_of_stock | price_changed`
(only `already_purchased` and `price_changed` have deterministic phone triggers;
force the others mock-side for those scenarios).

## 5. `POST /callback/schedule` `{ phone, slot_iso }`

Not-now path / pharmacist callback.

**200**
```json
{ "scheduled": true, "slot": "2026-07-22T15:00:00+05:30" }
```

## 6. `GET /rx/status?cart_id=`

Pharma Rx check for flagged items.

**200 (default OTC cart, e.g. CART-1001 — gate cleared, order can confirm)**
```json
{ "rx_required_items": [], "rx_on_file": true, "upload_url": null }
```
**200 (`…7777` cart — Schedule-H, drives Rx-block)**
```json
{ "rx_required_items": ["Azithromycin 500mg"], "rx_on_file": false, "upload_url": "https://rx.example/upload/CART-7777" }
```

## 7. `POST /notify/whatsapp` `{ phone, template, link }` — [P2] STUB

`template` ∈ `payment_link | rx_upload`. Proves the channel-handoff pattern only;
**no real message is sent** — say so plainly in the demo and write-up.

**200**
```json
{ "queued": true }
```
