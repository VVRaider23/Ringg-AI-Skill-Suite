# Journey Map — Pharma Cart Recovery (IN) [P0]

> DRAFT. The "across days" design. Voice legs are built on-platform **where
> TO_VERIFY item 12 allows**; WhatsApp legs are **diagrammed and stubbed**
> (`/notify/whatsapp`), never faked as live. No real message is sent in this build.

## Day-0 outbound call → outcome branches

```
                         ┌──────────────────────────────────────────────┐
   Day-0 outbound call → │ intro_disclosure → present_cart → rx_check    │
                         └──────────────────────────────────────────────┘
        outcome:
        ├─ order_confirmed ........ done. (recovered_value logged)
        ├─ rx_blocked ............. Rx branch → WhatsApp Rx-upload link [STUB] + pharmacist callback (Day-1)
        ├─ callback_scheduled ..... scheduled Day-1 voice call at chosen slot
        ├─ interested_not_now ..... WhatsApp payment-link nudge [STUB] + Day-1 voice call
        ├─ no_answer .............. platform retry settings (retry-on-voicemail max 2)
        ├─ voicemail .............. leave-voicemail per call settings
        ├─ declined ............... no further contact this campaign
        └─ dnd_optout ............. TERMINAL. logged. no further contact, ever.
```

## Multi-day cadence

| Day | Trigger | Channel | Action | Built? |
|---|---|---|---|---|
| 0 | Cart abandoned <2h, in window | Voice | Recovery call (this flow) | **Built** |
| 0 | interested_not_now / rx_blocked | WhatsApp | Payment-link or Rx-upload link | **Stub** (`/notify/whatsapp`) |
| 0 | no_answer | Voice | Retry per platform settings | Built (settings) |
| 1 | callback_scheduled | Voice | Scheduled call at chosen slot | Built (via campaign) |
| 1 | rx_blocked, link not used | Voice | Pharmacist callback | Built (`/callback/schedule`) |
| 1 | still interested_not_now | Voice | Follow-up call | Built (via campaign) |

## Inbound continuation leg (gated — TO_VERIFY item 12)

```
Customer calls back  →  identify by mobile_number  →  GET /order/status or GET /cart
                     →  RESUME mid-journey (do NOT restart the pitch)
                        ├─ order already confirmed → give ETA, offer help
                        ├─ cart still open → jump to present_cart / confirm path
                        └─ rx pending → jump to rx_branch
```

- Inbound call-back is cited as driving ~30-40% inbound per campaign
  (`[loom-2]`, directional).
- **Gate:** only built if a *workflow* agent can run `outbound_inbound` and an
  inbound call can enter the flow (TO_VERIFY item 12). If not (R8), ship the
  outbound Day-0 flow and mark this leg **"pending platform support"** — stated
  plainly, never faked.
- **Resume rule:** recognizing the caller and pulling their state, then continuing
  from the right node, is the whole point. Restarting the pitch from zero is a
  **fail** in the inbound-continuation eval scenario (Skill B, [P1]).

## Traceability to D0

Every D0 drop-off hypothesis has a home here: payment_failed → Day-0 opener +
WhatsApp payment link; rx_pending → Rx branch + upload link + pharmacist callback;
price comparison → coupon (held) in objection node; ETA doubt → factual ETA in
present_cart; opt-out → terminal DND path.
