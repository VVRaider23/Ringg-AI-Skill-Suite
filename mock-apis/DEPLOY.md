# DEPLOY — Always-on mock (permanent URL)

The laptop tunnel (`cloudflared` → `localhost:8080`) is **test-only** and its URL is
ephemeral. **It MUST NOT be the submitted mock URL.** For the submission, deploy
`flask_fallback/app.py` (which includes the order-status gate endpoint) to a permanent
host and re-point the dashboard tools at it.

---

## Recommended: Vercel (permanent, no expiry)

The mock is already wired for Vercel serverless — no app rewrite:

- `flask_fallback/api/index.py` serves the **same** `app.py` (one source of truth).
- `flask_fallback/vercel.json` routes every path to it (`includeFiles: app.py`).
- `flask_fallback/requirements.txt` installs Flask.
- Request logging goes to **stdout** (visible via `vercel logs`), because the
  serverless filesystem is read-only. Verified locally via the Flask test client.

### Steps
1. Install the CLI once: `npm i -g vercel` (or import the folder in the Vercel
   dashboard).
2. From **`mock-apis/flask_fallback/`**:
   ```
   vercel login        # first time only
   vercel deploy --prod
   ```
   Accept defaults; the project root is this folder.
3. Vercel prints a permanent URL, e.g. `https://<project>.vercel.app`.
4. Verify:
   ```
   curl https://<project>.vercel.app/cart?phone=9999941234
   curl "https://<project>.vercel.app/order/status?phone=9999948888"   # already_purchased:true
   curl "https://<project>.vercel.app/order/status?phone=9999941234"   # cart_state:active
   ```
5. Logs (per-request diagnostic): `vercel logs https://<project>.vercel.app`.

### Notes
- The first call after idle **cold-starts (~1-3s)** — within our 10s tool timeout.
- No file persistence on serverless: the `requests.log` diagnostic is **stdout-only**
  on Vercel (the file write silently no-ops).

---

## Alternative: PythonAnywhere (always-on process, persistent disk)

Runs `app.py` unchanged with a persistent filesystem (so `requests.log` works) and no
cold starts. Downside: the free tier disables the app after ~3 months of inactivity.

1. Free account → **Web** tab → **Add a new web app** → **Flask** → Python 3.10+.
2. **Files:** upload `flask_fallback/app.py`; console `pip install --user flask`.
3. **WSGI config file** → point it at the app:
   ```python
   import sys
   path = "/home/<youruser>/mysite"      # folder holding app.py
   if path not in sys.path:
       sys.path.append(path)
   from app import app as application     # Flask app object is named `app`
   ```
   Remove the boilerplate, **Reload** the web app.
4. Verify with the same curls as above against `https://<youruser>.pythonanywhere.com`.

---

## After deploy (either host)

- **Re-point every dashboard tool's `{BASE}`** to the new permanent URL: pre-call
  `get_cart`, `get_order_status`; on-call `get_rx_status`, `confirm_order`,
  `apply_coupon`, `notify_whatsapp_rx`, `schedule_callback`. Run one smoke-test call.
- Replace the `{DEPLOYED_BASE}` / `TODO(VV): deployed mock URL` placeholders in
  `README.md` and `writeup/WRITEUP.md` (submission block) with the real URL.
- With a permanent URL you can use the real phone triggers (`…8888` gate, `…5500`
  confirm-500) on real calls instead of the mock-side flip-and-revert.
