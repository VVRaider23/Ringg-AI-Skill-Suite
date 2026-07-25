# BUILD SHEET — Pharma Cart Recovery (IN) — v3 (click-level)

> Single runbook. Keep this open next to the dashboard and execute top to bottom.
> Built on the real RinggAI **Multi-Prompt** node model. The base flow (nodes 1-2,
> 6-18) is **verified live** (agent `6fa4b008-03bb-4348-92d9-6f72f1579486`;
> SC-001/007/011/012/013/017 all PASS). The **order-status gate** (nodes 3-5, new in
> v3) is **verified live** (SC-026, 2026-07-24 — greet → "you're all set" → End, no
> pitch). The **coupon / price-objection and callback branches** (nodes 9, 10, 15,
> plus a `callback_confirm_speak` close) were restored live (Option A) and **proven
> live 2026-07-25 — SC-003 (coupon → ₹441, order placed) and SC-006 (busy →
> callback booked, no order) both PASS**. Full prompt text lives in `flow.json`
> (canonical); this sheet is the paste-and-click companion. Pre-audit version:
> `BUILD_SHEET.DRAFT.md`.

Agent type: **outbound_inbound** · Primary **en-IN** · Secondary **hi-IN** ·
Voice: **a Sonic-3.5 voice** (multilingual, verified live for hi-IN/Hinglish) ·
`{BASE}` = your mock base URL.

## How to read this sheet (4 rules that make it build first try)

1. **Two chip types, never mixed.** When you see:
   - **`[[var: name]]`** → type `@`, pick `name` under **CUSTOM VARIABLES** (a `{}`
     chip). Use only for caller/campaign vars (`callee_name`, `mobile_number`) and
     agent-captured vars (`delivery_slot`).
   - **`[[chip: Api → field]]`** → type `@`, open **PRE-CALL / ACTION API SETTINGS**,
     drill the `>` next to the API, pick `field` (a `</>` chip). Use for every value
     the agent **speaks that comes from an API** (`cart_value`, `abandon_stage`,
     `rx_upload_url`). A `{}` chip of the same name renders **empty** — this is the
     #1 build bug.
2. **Every tool input keys off `[[var: mobile_number]]`.** The API param picker only
   exposes `custom_args`/`call_data`, so never bind `cart_id` / `delivery_slot` /
   `rx_upload_url` in a Query/Body. Key on `mobile_number`; the mock resolves the rest.
3. **Router variables must be scalars.** Any Logic Router reading an API value needs
   that Action's Response jq reduced to a scalar (e.g. `.rx_on_file | tostring`), or
   the comparison never matches and everything falls to Fallback.
4. **Agent nodes have separate fields.** Paste **Objective / Response Guidelines /
   Conversation flow / FAQs** into their own boxes (never one blob). **Intro Message
   exists on the entry agent only** (`intro_agent`).

> No global-guardrail field exists in Multi Prompt, so the AI-disclosure + opt-out
> rules live in **every Agent's Response Guidelines**, and opt-out is a Router branch
> to **End** (logged `dnd_optout`).

> **What's new in v3 (incremental build on the published agent):** add the pre-call
> tool `get_order_status` (A.2b); split the pitch out of `intro_agent`; add the
> **order-status gate** — `route_order_status` (node 3), `already_sorted_speak`
> (node 4), `pitch_agent` (node 5). Re-point `intro_agent` → `route_order_status`
> and `pitch_agent` → `route_intent`. Nodes 6-18 are unchanged.

---

## A. Workflow-level settings (right panel — do these first)

1. **Custom variables** (`{ }`): add `cart_id`, `customer_name`, `cart_value`,
   `abandon_stage`, `rx_on_file`, `rx_upload_url`, `delivery_slot`, `order_id`,
   **`already_purchased`, `cart_state`**. (`mobile_number` + `callee_name` auto.)
2. **Pre-call tools** → add **`get_cart`**: GET `{BASE}/cart`, Query row
   `phone` = `[[var: mobile_number]]`. Response tab → Test API → tick + map (jq):
   `.cart_id → cart_id`, `.customer_name → customer_name`, `.cart_value → cart_value`,
   `.abandon_stage → abandon_stage`. Timeout 10s.
2b. **Pre-call tools** → add **`get_order_status`** (NEW): GET `{BASE}/order/status`,
   Query row `phone` = `[[var: mobile_number]]`. Response tab → Test API → set jq
   **`.already_purchased | tostring → already_purchased`** (scalar!), `.cart_state →
   cart_state`. Timeout 10s.
3. **Custom analysis** → create (String / Boolean / Number available — platform-ref
   §7; `recovered_value` kept **String** as-built): `right_party`,
   `cart_presented`, `primary_objection`, `coupon_offered`, `coupon_accepted`,
   `rx_blocked`, `language_used`, `outcome`, `last_stage_reached`,
   `recovered_value` (String), `handled_end_to_end`. Prompts: see `flow.json`.
   Run **Test Analysis** once.
4. **Call settings** (Call section): voicemail detection ON, leave voicemail ON,
   retry max 2, max duration 300s, **Inactivity Duration 20s** (10s nudges "Are you
   still there?" mid-turn), graceful-exit ON. Campaign window 10:00-21:00 IST.
5. **Voice**: pick a **Sonic-3.5** voice; set primary en-IN + secondary hi-IN
   (a voice/language mismatch throws `VOICE_LANGUAGE_MISMATCH`).

---

## B. Nodes (add in this order on the canvas; Start → … → End)

> Start must open with an Agent/Speak (not Keypad/Collect/End/LLM-Router). Every
> Router needs an explicit **Fallback**. After an **Agent** node only a Router or
> End is legal; a **Speak** node goes to a Router or End.

### 1. `start` — **Start**
Connect its handle to node 2.

### 2. `intro_agent` — **Agent** (entry agent; greeting + right-party ONLY, no pitch)
- **Intro Message:** `Hi, this is Ria, an AI assistant calling on behalf of your pharmacy. Am I speaking with [[var: callee_name]]?`
- **Objective:** `Disclose that you are an AI, confirm the right party, and give a brief neutral reason for the call. Do NOT pitch the cart or quote a price here — the order-status gate runs immediately after.`
- **Response Guidelines:** `Say up front that you are an AI. Short sentences, one question at a time. Mirror the caller's language (Hindi/Hinglish). Apply the shared guardrails in full (opt-out terminal; no medical advice; WRONG-PERSON privacy; data-privacy/DPDP answer; controlled substances; language + human handoff).`
- **Conversation flow:** `After the intro, confirm you are speaking with the right person. If they are NOT the account holder, do not reveal any medicine or cart details — offer a callback to the account holder and end the call. If they are the right person, give a brief NEUTRAL reason keyed to [[chip: Get Cart → abandon_stage]] WITHOUT quoting a price or pitching: if payment_failed, "I'm calling about a recent order that didn't go through"; if browsing, "I'm calling about a couple of items you were looking at recently". Then hand off.`
- **FAQs:** (leave empty)
- **On-call tools:** none. **End-call:** enabled. → node 3.

### 3. `route_order_status` — **Router → LLM Router** (gate step 1 — pass-through)
> **Why LLM, not Logic (verified live):** after an **Agent** node only an **LLM Router
> or End** is offered (Logic Router is greyed), AND an LLM router / agent-prompt CANNOT
> branch on a variable. So the data-gate needs the chain **LLM (pass-through) → Action
> → Logic Router** (mirrors the working `get_rx_status → route_rx`).
- One condition (natural language): `Continue to check the order status.` → **`get_order_status_action`**

### 3b. `get_order_status_action` — **Action** (gate step 2 — fetch order status)
- GET `{BASE}/order/status`, Query row `phone` = `[[var: mobile_number]]`.
- Response tab → Test API → jq **`.already_purchased | tostring` → `already_purchased`** (scalar!).
- **On failure** → `pitch_agent` (fail-open — never claim an order is placed on an error).
- **On success** → `route_gate`.

### 3c. `route_gate` — **Router → Logic Router** (gate step 3 — deterministic branch)
- Condition: `already_purchased` **equals** `true` → **`already_sorted_speak`**
- Condition: `already_purchased` **equals** `false` → **`pitch_agent`** — **draw this as an
  explicit canvas edge**; the FALLBACK dropdown alone did NOT register as a reachable
  edge (Publish error "pitch_agent not reachable"). Point the condition variable at the
  **Get Order Status API output**, not the `{}` custom var (which renders empty).
- **Fallback → `pitch_agent`** (backstop).

### 4. `already_sorted_speak` — **Speak** (gate: "you're all set" close)
Language English. Phrase: `Looks like you're all set, that order's already taken care of. Thanks, and have a good day.` Interruptible ON. → `end_call`.

### 5. `pitch_agent` — **Agent** (NEW — the pitch, moved out of intro; reached only when NOT already purchased)
- **Objective:** `Give the reason for the call, present the cart total, and ask if they'd like to complete the order today. Reached only when the order is NOT already placed.`
- **Response Guidelines:** `Apply the shared guardrails in full. Voice-first, one question at a time, mirror the caller's language. If cart_state indicates expired / out_of_stock / price_changed, be honest about it and offer the current option or a callback rather than quoting the old price. Never give medical advice.`
- **Conversation flow:** `Give the reason keyed to [[chip: Get Cart → abandon_stage]] (payment_failed: "your payment didn't go through earlier, I can send a fresh link"; browsing: "you were looking at a couple of items, delivery is free"). Then say the total is [[chip: Get Cart → cart_value]] rupees, spoken as words, and ask if they would like to complete the order today.`
- **FAQs:** (leave empty)
- **On-call tools:** none. **End-call:** enabled. → node 6.

### 6. `route_intent` — **Router → LLM Router**
Conditions (each drag to its target):
- "Caller opts out / do-not-call / wrong person" → **`end_call`**
- "Caller is interested / wants to proceed" → **`rx_check_action`**
- "Caller raises an objection (price/trust/timing/already bought)" → **`objection_agent`**
- "Caller is busy / wants a callback" → **`callback_action`**
- **Fallback → `objection_agent`**

### 7. `rx_check_action` — **Action** (API `get_rx_status`)
- GET `{BASE}/rx/status`, Query row `phone` = `[[var: mobile_number]]`.
- Response tab → Test API → set jq **`.rx_on_file | tostring` → `rx_on_file`**
  (scalar!), and `.upload_url → rx_upload_url`. Timeout 10s.
- **On failure** output → `rx_branch_agent`. **On success** → node 8.

### 8. `route_rx` — **Router → Logic Router**
- Condition: `rx_on_file` **equals** `false` → **`rx_branch_agent`**
- Condition: `rx_on_file` **equals** `true` → **`confirm_agent`**
- **Fallback → `rx_branch_agent`** (never confirm on unknown Rx)

### 9. `objection_agent` — **Agent**
- **Objective:** `Handle price, trust, timing, or already-bought objections and move the caller toward completing the order or scheduling a callback.`
- **Response Guidelines:** `Keep the AI disclosure and opt-out rules in force. One question at a time. Never give medical advice. Offer a discount ONLY on a stated PRICE objection — never on trust or timing.`
- **Conversation flow:** `If the objection is about price, apply ten percent off using the apply_coupon tool, then state the new total [[chip: Apply Coupon → cart_value]] in words. If it is about trust or timing, reassure with free delivery and a fresh payment link — do NOT offer a discount. If they are ready, hand off to proceed; if not, offer a callback.`
- **On-call tool `apply_coupon`:** POST `{BASE}/coupon/apply`, Body `phone` =
  `[[var: mobile_number]]`, `coupon_code` = `SAVE10`. Response jq `.valid →
  coupon_valid`, `.new_total → cart_value`. Trigger: only on a stated price objection.
  On failure: keep the free-delivery offer. **End-call:** enabled. → node 10.

### 10. `route_after_objection` — **Router → LLM Router**
- "Resolved, ready to proceed" → `rx_check_action`
- "Not ready but open to a callback" → `callback_action`
- "Declines firmly (not an opt-out)" → `end_call`
- **Fallback → `callback_action`**

### 11. `confirm_agent` — **Agent**
- **Objective:** `Confirm the order value and delivery slot, get an explicit yes, then place the order. Reached only when the prescription gate has cleared.`
- **Response Guidelines:** `Never confirm if any Rx item is unverified. Do not confirm on silence — re-ask for an explicit yes. If the order API returns no order id, do NOT say the order is placed; offer a WhatsApp payment link instead. Stay in the caller's language.`
- **Conversation flow:** `Ask for the delivery slot the caller wants and remember it from the conversation. Repeat back in words: "that's your order for [[chip: Get Cart → cart_value]] rupees, delivered <the delivery time they gave you> — shall I place it?" — speak the slot from the conversation; do NOT insert a delivery_slot chip (a {} chip for it renders empty per §6b). Only call confirm_order after an explicit yes. If an order id comes back, confirm it and give the delivery slot; if not, tell them you'll send a payment link on WhatsApp to finish.`
- **On-call tool `confirm_order`:** POST `{BASE}/order/confirm`, Body `phone` =
  `[[var: mobile_number]]` (only). Response jq `.order_id → order_id`. Trigger: only
  after an explicit yes AND rx cleared. On failure spoken line: "I'm having trouble
  placing the order this second… I'll send you a payment link on WhatsApp." Route
  failure → `route_confirm`. **End-call:** enabled. → node 12.

### 12. `route_confirm` — **Router → Logic Router**
- `order_id` **is present** → `wrap_speak`
- `order_id` **is empty** → `wrap_speak_fallback`
- **Fallback → `wrap_speak_fallback`**

### 13. `rx_branch_agent` — **Agent** (never confirms; also the get_rx_status-failure sink)
- **Objective:** `Explain the prescription requirement and offer an upload link or a pharmacist callback. Never place the order.`
- **Response Guidelines:** `Never place the order. Never give medical advice. Keep the AI disclosure and opt-out rules in force. Keep the opening soft — this node is also reached when the Rx check failed, so do not assume the caller definitely has an Rx item; say a prescription check is needed.`
- **Conversation flow:** `Explain calmly that a valid doctor's prescription is needed before this can ship; do NOT place the order. Offer two options: text a secure upload link via WhatsApp ([[chip: Get Rx Status → rx_upload_url]]), or a pharmacist callback. Use the notify_whatsapp_rx tool if they choose the link; if they want a pharmacist, hand off to schedule a callback.`
- **On-call tool `notify_whatsapp_rx`:** POST `{BASE}/notify/whatsapp`, Body `phone`
  = `[[var: mobile_number]]`, `template` = `rx_upload` (STUB — link derived
  server-side). Response jq `.queued → queued`. On failure: promise the link, route
  → `callback_action`. **End-call:** enabled. → node 14.

### 14. `route_after_rx_branch` — **Router → LLM Router**
- "Wants a pharmacist callback" → `callback_action`
- "Will use the upload link" → `wrap_speak`
- **Fallback → `wrap_speak`**

### 15. `callback_action` — **Action** (API `schedule_callback`)
- POST `{BASE}/callback/schedule`, Body `phone` = `[[var: mobile_number]]` (only;
  preferred time is captured verbally, mock returns a default slot). Response jq
  `.scheduled | tostring → scheduled`. Timeout 10s. On failure: "I've noted your
  time, we'll call you then." → `wrap_speak`.

### 16. `wrap_speak` — **Speak**
Language English. Phrase: `Thanks for your time, dhanyavaad! You'll get what we agreed shortly. Goodbye.` Interruptible ON. → `end_call`.

### 17. `wrap_speak_fallback` — **Speak**
Language English. Phrase: `I'll send that payment link to your number now so you can finish the order. Shukriya, and have a good day.` Interruptible ON. → `end_call`.

### 18. `end_call` — **End**
Terminal for all outcomes (order_confirmed, callback_scheduled, rx_blocked, already_completed, declined, dnd_optout, dropped).

---

## C. Pre-launch checklist

- [ ] All 20 nodes wired; **every Router has a Fallback**; no Agent is followed by a Speak/Action.
- [ ] **Gate is the deterministic chain** `route_order_status` (LLM) → `get_order_status_action` (Action) → `route_gate` (Logic); `route_gate`'s `==false → pitch_agent` is a **drawn edge** (not just the fallback dropdown).
- [ ] **Order-status gate** wired: `intro_agent` → `route_order_status`;
      `already_purchased==true` → `already_sorted_speak` → End; `==false` (and
      Fallback) → `pitch_agent` → `route_intent`.
- [ ] `get_order_status` pre-call jq is the **scalar** `.already_purchased | tostring`.
- [ ] The pitch lives in `pitch_agent`, NOT `intro_agent` (intro never quotes a price).
- [ ] Disclosure + opt-out lines present in EVERY Agent's Response Guidelines.
- [ ] **Every spoken API value is a `</>` API-output chip** (cart_value, abandon_stage, rx_upload_url) — none are `{}` custom-var chips.
- [ ] **Every tool Query/Body keys off `mobile_number`** — no `cart_id`/`delivery_slot`/`rx_upload_url` bound in a tool.
- [ ] `route_rx` reads the **scalar** `rx_on_file` (Action jq `.rx_on_file | tostring`).
- [ ] Custom Analysis fields created; Test Analysis run once.
- [ ] Call → **Inactivity Duration 20s**; voice is Sonic-3.5 with en-IN + hi-IN.
- [ ] `agent_id` (editor header) + `workspace` recorded.
- [ ] **Publish.** Testing: **reload the page before every web call** (widget doesn't
      reset). The web-call form has no `mobile_number` field, so phone-keyed triggers
      (gate `…8888`, order-fail `…5500`) inject naturally on **real calls**; on the
      web form, force them **mock-side** (temporarily edit the response, restart mock,
      run, revert).

## D. Fallback (R2) — only if Multi Prompt were unavailable
Not needed: Multi Prompt is confirmed on this plan. Kept for the record: render the
same design as a single-prompt assistant with assistant-level pre/on/post tools and
the branch conditions embedded in the prompt.
