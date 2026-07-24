# Use Case — Pharma Cart Abandonment (input to Skill A)

> DRAFT. This is the exact input handed to `ringg-flow-generator`. It references
> the D0 `discovery-brief.md` as the preferred input; this file captures the
> structured brief the skill consumes.

- **Business:** Online pharmacy (Rx + OTC), India. Outbound cart-recovery campaign.
- **Call direction:** `outbound_inbound` (Day-0 outbound; inbound call-back
  continuation gated on TO_VERIFY item 12).
- **Languages:** primary `en-IN`, secondary `hi-IN` (Hinglish code-switching).
- **Success outcome(s):** `order_confirmed` (primary); acceptable secondary
  outcomes: `callback_scheduled`, `rx_blocked` (correctly routed),
  `dnd_optout` (correctly honored).
- **Available backend APIs:** the 7 endpoints in `mock-apis/API_CONTRACTS.md`
  (`/cart`, `/coupon/apply`, `/order/confirm`, `/order/status`,
  `/callback/schedule`, `/rx/status`, `/notify/whatsapp` [stub]).
- **Compliance constraints:** load `compliance-packs/india-pharma.md`
  (TRAI/TCCCPR + Schedule H/H1 + no-medical-advice + Hinglish).
- **Escalation policy:** pharmacist callback via `/callback/schedule` for Rx and
  medical questions; graceful exit + callback offer on repeated tool failure.
- **Key inputs from D0:** openers keyed to `abandon_stage`; coupon held for a
  stated price objection (Arm B default), not led with; priority queue favors
  high-AOV, <2h, payment-stage carts.
