# Day 30 — Final Assessment and Demo

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 29 — Load Test with Locust + Basic Monitoring](./day-29-load-test-monitoring.md) · Next: — (final day)

**Phase:** 5 — Deploy and Validate (final day)

**Measurable goal:** End-to-end demo: a Unity test client (or a curl script that mimics one) signs in via Firebase, saves game state, fetches it, posts a score, reads the leaderboard, and gets server time — all against the live HTTPS endpoint. You can explain every layer in your own words.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### No New Theory — Integration and Self-Assessment

Today is deliberately empty of new concepts. The job is to *integrate* the 29 days of pieces into one demonstrable thing, *demonstrate* it end-to-end against the live HTTPS endpoint, and *self-assess* honestly against the original Outcome list from `plan.md`.

The reason for a no-new-theory final day is pedagogical: novelty is the enemy of consolidation. If today introduced a 12th concept, you'd partially learn it and partially forget the previous 11. Instead you walk the full happy path — sign in, save, fetch, score, leaderboard, server time — and notice which steps you can explain crisply and which feel hand-wavy. The hand-wavy ones are the followups for the next 30 days, not today.

The one practical fact for today: the demo script is the artifact, the self-assessment is the deliverable, and "I cannot explain this layer in my own words" is a finding worth writing down — not a failure.

*Reference: [plan.md Outcome section](../plan.md)*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run final-integration and self-assessment days in real learning arcs — not a second teaching pass on the theory above.

- **The demo runs against the *live* HTTPS endpoint, not localhost. If you wouldn't show it to a stakeholder, it doesn't count.** A localhost demo proves you can run your own code; a production demo proves you shipped. The only thing the demo script knows about the environment is the URL — everything else is the same code path real clients would hit.
- **Self-assessment is honest or it's worthless. "Partial" and "not met" are acceptable verdicts; "fine" is not.** The point of writing it down is to surface what's still hand-wavy in your head. Each criterion gets met / partial / not met *plus* the concrete artifact that backs the verdict (file path, log line, response screenshot). "Trust me" is not an artifact.
- **Teach-back is the test of true understanding — pick the concept that scared you most.** If you choose the easy one, you're optimising for the score, not the learning. Async/await, OCC, sorted-set tiebreakers, JWT verification — pick the one where you'd hesitate in an interview, and write the explanation you wish someone had given you on Day 1.
- **"What I'd build next" names *three* specific follow-ups with rough effort estimates — never one vague "more polish".** Friends list, push notifications, observability stack, admin dashboard, soft-delete + data-export for GDPR — pick three you actually believe in and could scope. The plan is closed; the *project* is not.
- **The followups list and the "I cannot explain this layer in my own words" findings *are* the deliverable, not a footnote.** They're what tells you whether the next 30 days double down on the same backend or pivot to client/networking/ML/whatever. A graduation without a punch list of "things I now know I don't know" is just nostalgia.

## Exercises

### 1. Reproduce — End-to-end demo script
- **Task:** Write `scripts/demo.sh` (or a tiny Unity scene with `UnityWebRequest`) that performs the full happy path against your **production** URL: sign in → PUT save → GET save → POST score → GET leaderboard → GET server time. Print each response.
- **Definition of Done:** Script completes with all 200/201 responses against the live VM.
- **Acceptance Criteria:**
  - [ ] Uses HTTPS, not HTTP.
  - [ ] Token is a real Firebase ID token (not a fake).
  - [ ] Output is human-readable (parsed JSON, not raw blobs).
  - [ ] Run twice in a row: idempotent on save (ETag), score updates only if higher.

### 2. Reapply — Self-assessment against original outcome
- **Task:** Open the original Outcome list from `plan.md`. For each of the six criteria, write 2-3 sentences in `notes/day-30-assessment.md`: did you meet it? What's the evidence? If partial, what's missing and what would you do next?
- **Definition of Done:** All six criteria addressed honestly.
- **Acceptance Criteria:**
  - [ ] Each criterion has a verdict: met / partial / not met.
  - [ ] Each verdict is backed by a concrete artifact (file path, log line, screenshot, test result).
  - [ ] A "what I'd build next" section names 3 specific follow-ups (e.g., friends list, push notifications, observability stack).

### 3. Reapply — Teach-back
- **Task:** Pick the trickiest concept from the 30 days (candidates: async/await, optimistic concurrency, Redis sorted sets, Firebase token verification). Explain it in `notes/day-30-teachback.md` as if to a future-you who forgot everything.
- **Definition of Done:** A 1-page explanation a stranger could follow.
- **Acceptance Criteria:**
  - [ ] Includes a worked example with code.
  - [ ] Names at least one common pitfall and how to spot it.
  - [ ] Cites the authoritative source you would re-read first.

## Self-Check

- Show the demo to one other person (or rubber-duck it). Could they ask a question you cannot answer? If yes, that's tomorrow's reading list — you've finished the plan, but not the learning.
