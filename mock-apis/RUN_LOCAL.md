# Running the mock locally (chosen path — Beeceptor free tier was unreliable, R4)

Beeceptor's free tier wouldn't serve saved rules reliably, so we run the Flask
mock locally and expose it with a Cloudflare quick tunnel (no signup, no
interstitial, reachable by RinggAI's servers).

## Currently running (this session)
- Flask on `:8080` (venv at `mock-apis/flask_fallback/.venv`)
- Cloudflare tunnel → **`https://ward-level-intervention-lot.trycloudflare.com`**

> The `trycloudflare.com` URL is **ephemeral** — it changes every time cloudflared
> restarts. If you restart, grab the new URL and update it in the RinggAI tool
> configs (it's the `{BASE}` in every pre-call/on-call API).

## Start / restart (two terminals)

**Terminal A — the mock server:**
```
cd "/Users/vibudhvishal/Desktop/Claude Projects/RingAI/mock-apis/flask_fallback"
PORT=8080 ./.venv/bin/python app.py
```
(First time only, if the venv is gone: `python3 -m venv .venv && ./.venv/bin/pip install flask`.)

**Terminal B — the public tunnel:**
```
cloudflared tunnel --url http://localhost:8080
```
Copy the printed `https://<random>.trycloudflare.com` — that's your `{BASE}`.

## Smoke test
```
BASE="https://<your-tunnel>.trycloudflare.com"
curl -s "$BASE/cart?phone=98765"                 # OTC cart, 490
curl -s "$BASE/cart?phone=99997777"              # Schedule-H cart
curl -s "$BASE/rx/status?cart_id=CART-7777"      # rx_on_file:false (blocks)
curl -s -X POST "$BASE/order/confirm" -H "Content-Type: application/json" -d '{"cart_id":"CART-1001","delivery_slot":"Thu PM"}'
```

## Deterministic triggers (unchanged)
- phone ends `0000` → 404 empty cart
- phone ends `7777` → Schedule-H item, `rx_on_file:false`
- `cart_id = CART-ERR` (POST) → 500
- `coupon_code = EXPIRED10` → `valid:false`
- `cart_id = CART-SLOW` → ~8s delay (raise the RinggAI Action node Timeout above 8s to trigger a timeout)

## Keep it alive
Leave both terminals running during the RinggAI build + test calls. If the Mac
sleeps or a process dies, restart both and re-point `{BASE}`.
