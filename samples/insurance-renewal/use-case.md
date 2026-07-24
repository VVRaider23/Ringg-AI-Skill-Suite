# Use Case — Insurance Renewal Reminder (input to Skill A) [P1]

> DRAFT. Outputs-only sample (no live build) to prove the skills generalize.
> PolicyBazaar-flavored motor/health renewal reminder, India.

- **Business:** Insurance aggregator/insurer, India. Outbound renewal-reminder
  campaign for policies nearing expiry.
- **Call direction:** `outbound` (inbound continuation out of scope for this
  sample).
- **Languages:** primary `en-IN`, secondary `hi-IN`.
- **Success outcome(s):** `renewed` (primary); `callback_scheduled`,
  `dnd_optout` (honored).
- **Backend APIs (design intent — no mock built for this sample):**
  `GET /policy?phone=` (policy, premium, expiry, no-claim bonus),
  `POST /renew {policy_id}` (payment link), `POST /callback/schedule`.
- **Compliance constraints:** same TRAI/TCCCPR treatment as commercial comms
  (AI disclosure, DND opt-out terminal, 10:00-21:00 IST window). No Schedule-H
  analogue. Do NOT give financial/coverage advice beyond factual policy terms;
  redirect suitability questions to a licensed advisor (conservative — verify
  IRDAI advertising/telemarketing norms before production).
- **Escalation policy:** licensed-advisor callback for coverage/suitability
  questions.
- **Openers keyed to state:** `days_to_expiry` and `lapsed` drive the opener
  (renew-before-lapse vs reinstate-after-lapse).
