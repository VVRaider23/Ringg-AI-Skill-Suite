# Beeceptor Setup (primary mock backend)

Fast, no-code mock for the 7 endpoints in `API_CONTRACTS.md`. Free-tier request
limits are unknown until tested — if they bite mid-eval, switch to the Flask
fallback (one base-URL change). PRD R4.

## 1. Create the endpoint

1. Go to beeceptor.com → create a mock server, e.g. `ringg-pharma`.
2. Base URL becomes `https://ringg-pharma.free.beeceptor.com`. This is `{BASE}`.

## 2. Add rules (Mocking Rules → New Rule)

Create one rule per behavior below. Match by **path + method**, and where a
deterministic trigger is needed, add a **body/query match**. Order matters — put
the specific trigger rules ABOVE the default rule for each path.

### `GET /cart`
- **Rule A (404 trigger):** path `/cart`, query `phone` **ends with** `0000` →
  status **404**, body `{"error":"cart_not_found"}`.
- **Rule B (Schedule-H trigger):** path `/cart`, query `phone` **ends with**
  `7777` → status **200**, body = the `_schedule_h_cart` JSON from
  `API_CONTRACTS.md` (`Azithromycin 500mg`, `rx_required:true`, `abandon_stage:rx_pending`).
- **Rule C (default):** path `/cart` → **200**, body = the normal cart JSON
  (`CART-1001`, `abandon_stage:payment_failed`).

### `POST /coupon/apply`
- **Rule A:** body contains `"coupon_code":"EXPIRED10"` → 200
  `{"valid":false,"discount_pct":0,"new_total":490,"message":"coupon expired"}`.
- **Rule B (default):** 200 `{"valid":true,"discount_pct":10,"new_total":441,"message":"10% applied"}`.

### `POST /order/confirm`
- **Rule A (500 trigger):** body contains `"cart_id":"CART-ERR"` → **500**
  `{"error":"internal_error"}`.
- **Rule B (default):** 200
  `{"order_id":"ORD-5501","status":"confirmed","payment_link":"https://pay.example/ORD-5501","eta":"Tomorrow, 6-9 PM"}`.

### `GET /order/status`
- 200 `{"order_id":"ORD-5501","status":"confirmed","eta":"Tomorrow, 6-9 PM"}`.

### `POST /callback/schedule`
- 200 `{"scheduled":true,"slot":"2026-07-22T15:00:00+05:30"}`.

### `GET /rx/status`
- **Rule A:** query `cart_id=CART-7777` → 200
  `{"rx_required_items":["Azithromycin 500mg"],"rx_on_file":false,"upload_url":"https://rx.example/upload/CART-7777"}`.
- **Rule B (default, incl. CART-1001 OTC cart):** 200
  `{"rx_required_items":[],"rx_on_file":true,"upload_url":null}`.

### `POST /notify/whatsapp` — [P2] STUB
- 200 `{"queued":true}`. No real message sent.

## 3. Delay trigger (`CART-SLOW`)

Beeceptor supports a per-rule response delay on paid plans. If available, add a
rule: body contains `"cart_id":"CART-SLOW"` → same 200 body with an ~8s delay.
**If the free plan lacks delay rules, use the Flask fallback for the CART-SLOW
timeout scenario** and note it in the results log.

## 4. Wire into RinggAI

Attach these as assistant-level pre/on/post-call tools (platform reference §6) or
per-node tools if the Day-1 audit (TO_VERIFY item 4) confirms per-node attachment.
Use `{BASE}` + the path from `API_CONTRACTS.md`; map inputs from `@{{variable}}`.

## 5. Switching to Flask

If limits bite: deploy `flask_fallback/app.py` (PythonAnywhere or local + tunnel),
then change `{BASE}` in the tool configs to the Flask URL. Contracts are identical,
so nothing else changes.
