# BUILD SHEET — Insurance Renewal Reminder (IN) [P1]

> DRAFT, outputs-only. Not built live in this assignment — ships to prove the
> skills generalize. Same audit gate applies (node types unverified). Insurance
> backend APIs are design intent; no mock is provided for this sample.

Agent type: **outbound** · Primary: **en-IN** · Secondary: **hi-IN**

## Global settings

**First Message** (Interruptible ON):
```
Hi, this is Ria, an AI assistant calling on behalf of your insurer. Am I speaking with @{{callee_name}}?
```

**Global guardrails:** AI disclosure; opt-out terminal ("mujhe dobara call mat
karna"); mirror language; **no coverage/suitability or financial advice** (factual
policy terms only, redirect to a licensed advisor — verify IRDAI norms before
production); repeat back policy last-digits + premium before sending the link.

**Call settings:** voicemail detection ON; leave voicemail ON; retry max 2; max
duration 240s; inactivity 15s; graceful-exit ON; schedule window 10:00-21:00 IST.

**Variables:** `callee_name`, `mobile_number` (CSV/auto); `policy_id`,
`premium_amount`, `days_to_expiry`, `lapsed`, `ncb_pct` (API `/policy`);
`primary_objection` (extracted).

**Custom Analysis:** `right_party` (Bool), `renewal_presented` (Bool),
`primary_objection` (String), `language_used` (String), `outcome` (String),
`last_stage_reached` (String), `handled_end_to_end` (Bool).

**Tools (design intent):** `get_policy` GET `/policy?phone=@{{mobile_number}}`;
`renew_policy` POST `/renew {policy_id}`; `schedule_callback` POST
`/callback/schedule {phone, slot_iso}`.

## Nodes (build order)

1. `intro_disclosure` — AI disclosure + right-party; `get_policy` at entry.
   Transitions: wrong person → `wrap_end`; found → `present_renewal`; default →
   `present_renewal`.
2. `present_renewal` — premium + days-to-expiry + no-claim bonus opener.
   Transitions: renew → `capture_renewal`; concern → `handle_objection`; busy →
   `schedule_callback`; default → `handle_objection`.
3. `handle_objection` — factual NCB/price framing; advisor callback for
   suitability. Transitions: resolved → `capture_renewal`; advisor/think →
   `schedule_callback`; firm decline → `wrap_end`; default → `schedule_callback`.
4. `capture_renewal` — repeat back policy + premium; `renew_policy` after explicit
   yes. On failure: don't claim success; promise link by text. Default → `wrap_end`.
5. `schedule_callback` — book callback; `schedule_callback` tool. Default →
   `wrap_end`.
6. `wrap_end` — summarize + end; terminal for opt-out.

## Pre-launch checklist

- [ ] 6 nodes entered; each with a fallback transition
- [ ] Guardrails include no-advice + opt-out-terminal
- [ ] Tools mapped to real insurer endpoints (replace design-intent stubs)
- [ ] Analysis fields (Boolean/String) created; Test Analysis run
- [ ] Schedule limited to 10:00-21:00 IST
