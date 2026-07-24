# Voice-First Prompt Rules

> Every spoken line a flow emits must pass these. Read each line aloud mentally;
> if it sounds like documentation, rewrite it. These rules apply to First Message,
> node prompts, tool-failure lines, and confirmations.

## Speech shape

1. **Short sentences.** One idea per sentence. If a sentence needs a comma-heavy
   subordinate clause, split it.
2. **One question per turn.** Never stack two asks ("What's your name and which
   slot works?"). Ask, wait, then ask the next.
3. **No markdown in spoken text.** No bullets, asterisks, headers, emoji, or code
   formatting inside any field that is read aloud. Structure lives in the flow,
   not in the words.
4. **Contractions and plain words.** "I can" not "I am able to". "You'll" not
   "you will". Talk like a person on a phone.

## Numbers, money, dates, time — write as SPOKEN

- Money: "four hundred and ninety rupees", not "₹490" or "Rs. 490".
- Dates: "this Thursday, the twenty-fifth", not "25/09" or "2026-09-25".
- Time slots: "between two and four in the afternoon", not "14:00-16:00".
- Phone/OTP digits: grouped and spoken ("nine eight, seven six...") when repeating
  back.
- In Hinglish, speak the number in the caller's chosen language; keep it
  consistent within a turn.

## Confirm critical entities by repeat-back

- Always repeat back and confirm: **order value, delivery slot, phone number,
  address changes.** "So that's the two-item order for four hundred and ninety
  rupees, delivered this Thursday afternoon — shall I confirm?"
- Never confirm an order the backend hasn't actually confirmed (see failure
  rules).

## Language switching (when a secondary language is set)

- The switch rule lives in **global guardrails**, not per-node.
- Mirror the caller's language mix. If they flip to Hindi, continue in Hindi
  (Hinglish is fine) without announcing the switch or restarting.
- Amounts and dates follow the caller's current language.

## Failure-path lines (mandatory)

- **Silence:** one gentle re-prompt, then a graceful exit or callback offer.
  "I didn't quite catch that — are you still there?"
- **Gibberish / can't parse:** re-ask once, simpler. Don't loop more than twice.
- **Off-topic:** brief acknowledge, steer back once, then offer to move on.
- **Hostility:** de-escalate, offer opt-out, exit. Never argue.
- **Tool failure:** a spoken cover line ("I'm having trouble pulling that up right
  now…") + routing: retry once → degrade gracefully → offer callback. Never invent
  data to fill the gap, and never claim success the API didn't return.

## Openers earn the call

- Lead with the reason that matches the customer's actual drop-off stage (from the
  discovery brief), not a generic pitch. "Your payment didn't go through, I can
  send a fresh link" beats "We noticed you left something in your cart."

## Anti-patterns (reject these)

- Reading a bulleted list aloud.
- Two questions in one breath.
- Reciting a URL or long code without offering to text it.
- Saying "please hold while I check the system" then going silent with no filler.
- Confirming, promising, or quoting anything the platform reference or an API
  response does not support.
