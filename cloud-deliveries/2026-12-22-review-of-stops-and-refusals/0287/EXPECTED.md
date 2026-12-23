# 0287 · What I expect, written before the author's answers

Read so far: the brief, E3/EDITION.md whole, E3/REFERENCE.md, part of PROGRAM-INPUT.md, and the author's REPORT, FREEZE, COVERAGE, OPEN and HANDOFF, plus one document.
Not opened yet: ANSWERS, TAPES, RESULTS, model_a.py, model_b.py, run.py, audit.py. Nothing run yet.
Pairs are [work, construction]. "Paid" counts committed events.

## 1. Stops (EDITION.md E3-e)

- before-quote: requested null, debit [0,0], no assignment, no hold. The committed prefix and pair are those before the site. Outstanding [0,0].
- hold: the full pair is outstanding. One release. No debit. Prefix as before-quote. Final availability is grant minus prefix.
- commit: the target is paid and counted. Prefix one longer. Outstanding [0,0]. The sample of the selected event stays.
- All three end `stop` with only the cause. No result, no failure, no value access.
- No matcher line after a stopped ruled call, at each of the three points, also when no rule would match. So a stop at commit of an unmatched call gives an interrupted run, not a failure.
- Open subjects get one cut each, innermost first. A failure gives no cut.
- Linked-exact: the debit and what is left right after the selected Commit. Without that Commit: [0,0] and the final availability. Ordinary: neither.
- A site is reached before its quote, so a stop before quote carries the visit it would have had.
- A target or schedule fault is a document error: exit 2, no record. A legal visit never reached changes nothing.
- Refusal against schedule: before-quote comes first, so it stops even without credit. A failed check never reaches the full hold or Commit, so with hold or commit the run ends by the cut and a ruled call reports `unreached`.

## 2. Where I expect errors

1. The contribution of a case (one) in wrong-kind rows and in forms. 2. Activation numbers after a self replacement. 3. The sample when the selected event is the target. 4. The order of rows in lets with nested calls. 5. Counts named "visit" for repeated reads. 6. "Row" of get when the subject is none. 7. Subject cut when the target is the last event of the subject at commit (the subject is still open, since the select comes later).

## 3. Own documents for the two gaps, by hand from the E3-b table

Grant [1000,100]. Programme TWICE: `main(x) = let _ = f(x) in f(x)`, target the operation in `f`, visit 2. Prefix / committed pair before the target / pair of the target:

| Class | f(x), x | Prefix | Pair before | Target |
|---|---|---:|---|---|
| add, sub, compare wrong-kind | op(x,x), x=() | 10 | [12,0] | [3,0] |
| case.form | option.1(x), x=1 | 8 | [10,2] | [3,2] |
| tuple.form | (x), x=1 | 8 | [10,2] | [3,2] |
| get.inside | get(x,0), x=(()) | 10 | [12,0] | [3,0] |
| get.outside | get(x,0), x=() | 10 | [12,0] | [3,0] |
| get.wrong-kind | get(x,x), x=2 | 10 | [14,0] | [5,0] |
| length.tuple | length(x), x=() | 8 | [9,1] | [2,1] |
| length.wrong-kind | length(x), x=2 | 8 | [10,0] | [3,0] |

The eleventh class, top.entry, cannot have a second visit.

Callee stopped inside the caller's open subject, x=1 unless noted, target the case formation [3,2]:

- OPEN1: main analyses f(x), f = option.1(x). Prefix 4, [4,0]. One cut: main, visit 1, activation 1.
- OPEN2: main analyses f(x), f analyses g(x), g = option.1(x). Prefix 6, [6,0]. Cuts: f's analysis (activation 2), then main's (activation 1).
- OPEN3: f(n) = analyse compare(n,0): equal gives option.1(n), else analyse f(n-1). x=2. The same analysis site is open twice. Prefix 21, [137,8]. Cuts: visit 2 (activation 3), then visit 1 (activation 2).

Ready call without a matching rule, r has the one head option.1(()), x=1. Target the call [1,0]:

- Unscheduled: failure, paid 3, [3,0], payload r and [1].
- before-quote 2, [2,0]; hold 2, [2,0], one release of [1,0]; commit 3, [3,0]. Never a matcher line, never a failure.
- The same call as the subject of main's analysis: one cut at each point; unscheduled failure has no cut.
- Grant [2,0]: before-quote stops by the host; hold and commit end by the work cut, with `unreached`.
- Grant [3,0], commit: host stop with 0 left.
