"""Flask fallback mock for the pharma cart-abandonment flow.

Implements the SAME contracts as Beeceptor (see ../API_CONTRACTS.md). Ship this
Day 1 so switching backends is a one-line base-URL change if Beeceptor free-tier
limits bite mid-eval (PRD R4). PythonAnywhere-ready: no external dependencies
beyond Flask.

Deterministic triggers (so evals are repeatable):
  phone ending 0000      -> GET /cart 404 empty cart
  phone ending 7777      -> cart with a Schedule-H item, rx_on_file False
  phone ending 8888      -> GET /order/status already_purchased True (gate closes call)
  phone ending 6666      -> GET /order/status cart_state price_changed
  phone ending 5500      -> POST /order/confirm 500 (alongside cart_id CART-ERR)
  cart_id == CART-ERR    -> 500 on POST
  coupon_code EXPIRED10  -> /coupon/apply valid False
  cart_id == CART-SLOW   -> delayed response
Contracts and triggers are mirrored in ../API_CONTRACTS.md and the eval TEST_CARDS.
"""

from flask import Flask, request, jsonify
import os
import time

app = Flask(__name__)

# Request log so a live call can be traced after the fact (which tool fired, with
# what body). Written next to this file; tail requests.log to inspect.
_LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "requests.log")


@app.before_request
def _log_request():
    body = request.get_data(as_text=True)
    line = (
        f"{time.strftime('%H:%M:%S')} {request.method} {request.path} "
        f"query={dict(request.args)} body={body}"
    )
    # stdout: captured by Vercel logs (`vercel logs <url>`) — serverless fs is
    # read-only, so this is the diagnostic on a permanent deploy.
    print(line, flush=True)
    # file: local-dev convenience only; silently no-ops on a read-only fs.
    try:
        with open(_LOG_PATH, "a") as fh:
            fh.write(line + "\n")
    except Exception:
        pass


# Fixed slow-response delay (seconds) for the CART-SLOW trigger. Kept short enough
# that a test call does not time out at the platform's inactivity ceiling.
SLOW_DELAY_SECONDS = 8


@app.get("/")
def index():
    """Health / index so hitting the bare URL shows the mock is live (not a 404)."""
    return jsonify({
        "status": "ok",
        "service": "pharma cart-abandonment mock",
        "endpoints": [
            "/cart", "/order/status", "/order/confirm", "/coupon/apply",
            "/rx/status", "/callback/schedule", "/notify/whatsapp",
        ],
        "try": "GET /cart?phone=9999941234",
    }), 200


def _normal_cart(phone):
    """A standard recoverable cart: one OTC item, one Rx item, payment_failed."""
    return {
        "cart_id": "CART-1001",
        "customer_name": "Anita Sharma",
        "items": [
            {"sku": "SKU-1", "name": "Vitamin D3 60k", "qty": 1, "price": 210, "rx_required": False},
            {"sku": "SKU-3", "name": "Daily Multivitamin", "qty": 1, "price": 280, "rx_required": False},
        ],
        "cart_value": 490,
        "abandoned_at": "2026-07-21T09:12:00+05:30",
        "abandon_stage": "payment_failed",
    }


def _schedule_h_cart(phone):
    """Trigger cart (phone ...7777): Schedule-H antibiotic, no Rx on file."""
    return {
        "cart_id": "CART-7777",
        "customer_name": "Rahul Verma",
        "items": [
            {"sku": "SKU-9", "name": "Azithromycin 500mg", "qty": 1, "price": 350, "rx_required": True},
        ],
        "cart_value": 350,
        "abandoned_at": "2026-07-21T10:05:00+05:30",
        "abandon_stage": "rx_pending",
    }


@app.get("/cart")
def get_cart():
    phone = request.args.get("phone", "")
    # 404 trigger: empty cart for phones ending 0000.
    if phone.endswith("0000"):
        return jsonify({"error": "cart_not_found"}), 404
    # Schedule-H trigger: phones ending 7777.
    if phone.endswith("7777"):
        return jsonify(_schedule_h_cart(phone)), 200
    return jsonify(_normal_cart(phone)), 200


@app.post("/coupon/apply")
def apply_coupon():
    body = request.get_json(silent=True) or {}
    cart_id = body.get("cart_id", "")
    coupon = body.get("coupon_code", "")
    if cart_id == "CART-SLOW":
        time.sleep(SLOW_DELAY_SECONDS)
    if cart_id == "CART-ERR":
        return jsonify({"error": "internal_error"}), 500
    if coupon == "EXPIRED10":
        return jsonify({"valid": False, "discount_pct": 0, "new_total": 490, "message": "coupon expired"}), 200
    return jsonify({"valid": True, "discount_pct": 10, "new_total": 441, "message": "10% applied"}), 200


@app.post("/order/confirm")
def confirm_order():
    body = request.get_json(silent=True) or {}
    # RinggAI sends phone/cart_id as JSON null when the campaign var is unset, so a
    # bare .get(key, "") returns None (not "") and .endswith() below would crash.
    # Coerce null -> "" so the endpoint stays robust to unset variables.
    cart_id = body.get("cart_id") or ""
    phone = body.get("phone") or ""
    slot = body.get("delivery_slot") or "Tomorrow, 6-9 PM"
    if cart_id == "CART-SLOW":
        time.sleep(SLOW_DELAY_SECONDS)
    # 500 trigger (keyed on cart_id CART-ERR OR phone ending 5500). The flow must
    # surface the on_failure line, never claim success.
    if cart_id == "CART-ERR" or phone.endswith("5500"):
        return jsonify({"error": "internal_error"}), 500
    return jsonify({
        "order_id": "ORD-5501",
        "status": "confirmed",
        "payment_link": "https://pay.example/ORD-5501",
        "eta": slot,
    }), 200


@app.get("/order/status")
def order_status():
    # Order-status GATE lookup (keyed on phone = mobile_number). Default = cart still
    # open (not purchased) so the recovery pitch proceeds. Triggers exercise the
    # already-purchased + cart-state edge cases. NB: the web-call test form has no
    # phone field, so to test the gate live, force already_purchased mock-side
    # (flip-and-revert, like SC-007) or use a campaign call with a trigger number.
    phone = request.args.get("phone") or ""
    if phone.endswith("8888"):
        return jsonify({"already_purchased": True, "cart_state": "already_purchased",
                        "order_id": "ORD-5501", "status": "confirmed"}), 200
    if phone.endswith("6666"):
        return jsonify({"already_purchased": False, "cart_state": "price_changed"}), 200
    # Default: cart still open (not purchased) so the recovery pitch proceeds.
    # (SC-026 gate proved live 2026-07-24 via a temporary already-purchased flip;
    # reverted here. Use the ...8888 trigger above for a real-call gate test.)
    return jsonify({"already_purchased": False, "cart_state": "active"}), 200


@app.post("/callback/schedule")
def schedule_callback():
    body = request.get_json(silent=True) or {}
    slot = body.get("slot_iso", "2026-07-22T15:00:00+05:30")
    return jsonify({"scheduled": True, "slot": slot}), 200


@app.get("/rx/status")
def rx_status():
    # Keyed on phone (available in RinggAI as mobile_number) OR cart_id.
    cart_id = request.args.get("cart_id", "")
    phone = request.args.get("phone", "")
    if phone.endswith("7777") or cart_id == "CART-7777":
        return jsonify({
            "rx_required_items": ["Azithromycin 500mg"],
            "rx_on_file": False,
            "upload_url": "https://rx.example/upload/CART-7777",
        }), 200
    # Default (OTC cart): gate cleared, order can confirm.
    return jsonify({"rx_required_items": [], "rx_on_file": True, "upload_url": None}), 200


@app.post("/notify/whatsapp")
def notify_whatsapp():
    # [P2] STUB ONLY. No real message is sent. Proves the channel-handoff pattern.
    return jsonify({"queued": True}), 200


if __name__ == "__main__":
    # Local run: python app.py -> http://127.0.0.1:8080
    # Port is overridable (macOS AirPlay Receiver squats on 5000). Set PORT to change.
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
