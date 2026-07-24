# Assumptions — Pharma Cart Recovery (IN)

> DRAFT. Every assumption Skill A made, why, and the exact question to ask the
> stakeholder. Nothing here was silently baked into a prompt. Platform-fact
> assumptions are also mirrored in `flow.json` `grounding_gaps` and gated by
> `TO_VERIFY.md`.

## Platform assumptions (blocking — resolve in Day-1 audit)

| # | Assumption | Why | Ask the stakeholder / verify |
|---|---|---|---|
| A1 | Node types are `conversation` and `extract` | Assignment implies both exist | TO_VERIFY item 1: record exact palette names |
| A2 | Tools can attach per-node | Cleaner design; matches the flow model | TO_VERIFY item 4: per-node vs assistant-level only (R3) |
| A3 | A global prompt/persona field exists | Guardrails belong global, not per-node | TO_VERIFY item 6 |
| A4 | An end/terminal node capability exists | `wrap_end` needs to end the call | TO_VERIFY item 7 |
| A5 | Workflow agents can run `outbound_inbound` with an inbound entry | Journey continuation leg depends on it | TO_VERIFY item 12 (R8 fallback: outbound-only) |
| A6 | Custom Analysis supports only Boolean/String (numeric unconfirmed) | Only these were seen `[docs][loom-2]` | TO_VERIFY analysis-types: confirm numeric for `recovered_value` |

## Business assumptions

| # | Assumption | Why | Ask the stakeholder |
|---|---|---|---|
| B1 | Coupon is **held** for a stated price objection (Arm B default) | Protects margin; A/B tests lead-with-discount vs value-first | Confirm default arm and coupon budget |
| B2 | Discount is a flat 10% (`SAVE10`) | Matches mock `/coupon/apply` | Confirm real coupon codes and caps |
| B3 | Delivery is free (used in objection handling) | Common recovery lever | Confirm free-delivery threshold |
| B4 | Secondary language is `hi-IN` (Hinglish) | India market, code-switching common | Confirm target regions / other languages |
| B5 | Cart-recovery treated as **commercial** comms under TRAI | Conservative default absent recorded consent | Confirm consent status per customer segment |
| B6 | Pharmacist callback is the escalation for Rx + medical questions | Compliance-safe human path | Confirm pharmacist callback SLA and hours |
| B7 | `abandon_stage` drives the opener | From D0 discovery brief | Confirm stage values available in production data |

## Data / API assumptions

| # | Assumption | Why | Ask / verify |
|---|---|---|---|
| D1 | The 7 mock endpoints mirror production contracts | Build + test parity | Map to real endpoints before production |
| D2 | `mobile_number` is the cart lookup key | Matches `/cart?phone=` | Confirm real lookup key (phone vs customer_id) |
| D3 | Recovery window ~1-2h drives scheduling | Directional vendor guidance | Confirm production abandonment-to-call latency |

## Explicitly NOT assumed (surfaced as gaps, not invented)

- Exact node-type names, transition mechanics, and per-node tool support — left as
  `grounding_gaps`, not guessed from other platforms.
- COD availability logic — flagged in D0 as a hypothesis; no branch built (no mock
  field).
- Any TRAI penalty numbers or Schedule-H list contents beyond the sourced summary.
