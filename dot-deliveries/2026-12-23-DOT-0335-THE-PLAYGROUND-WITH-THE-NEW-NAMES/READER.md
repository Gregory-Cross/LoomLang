# 0335 independent author-side desk review — PASS WITH NITS

**Scope.** Read every changed line of the candidate relative to the exact
staged bound playground, and searched all bound playground text/source for
old identity/reuse references. Source desk reading only: no browser, native
execution, fault replay or outside acceptance. The requested other-machine
browser review remains NOT RUN.

**INFERENCE (positive).** `loom.js` 865–903 has per-Run WeakMap identity and
a fresh BigInt counter beginning at 0; 927–952 moves formation only after
successful allowance and pre-Commit checks, retains it for a Commit stop,
and never allocates an ordinal at refusal, before-quote or hold. Each
forming constructor in 957–977 creates a new JS object; references to earlier
values are not rewritten when an equal new value forms. Local/literal/get
and wrong-kind none are plain nonforming returns. Tuple-length, natural
arithmetic and compare are genuine formations. Rooted catalogue values use
their labels except seeded canonical zero; rooted empty/none reused as
seed constants when present, otherwise installed separately. A later equal
computed zero/empty/none nevertheless receives the next ordinal.
`Catalogue.hold` 202–219 still enforces duplicate supplied-content rejection
at 270–271, legitimately distinct from runtime naming. The surviving
"shared tuples" edge cases describe catalogue sharing, not stale policy.

**INFERENCE (comparison).** `test/compare.mjs` 78–115 projects actual Stage
and Commit names, ordered formation names/slots, and detects any Stage
or publication interned field. 135–155 independently obtains the playground
returned names from its value identity. Existing site, visit, activation,
pricing, balance, free-step and outcome comparisons retained at 96–98 and
163–172. The comparison is of these exact projected fields, not every
private record member or value contents; structural reference details and
projection access references are outside the previously advertised
scope. Removing a prior "content hit" bit is the required changed rule,
not loss of that old policy's correctness. The five fault commands in
`test/names.mjs` are isolated comparator challenges, not five production
runtime mutations; no such execution claimed here.

**Nits/limits.**
1. Extracted `recordSide` (compare.mjs 83) interpolates `key` outside
   its new function scope when a terminal projection is missing. It fails
   closed but throws ReferenceError, obscuring the intended diagnostic.
   Pass a context label or use a generic message.
2. README's historical "loom.js ... is unchanged since" (near line 53)
   conflicts with this candidate. Qualify as unchanged **until this naming
   change**. Existing old suite/browser results are otherwise labelled
   historical, and example 11 correctly explains equal values meaning
   two different names with full price for each formation.
3. compare.mjs 40 inherits text() serialization that replaces quoted
   strings matching "#digits" with bare numbers. Name fields now enlarge
   this type-alias risk: a supplied literal label "#1" and malformed numeric
   reference 1 project to the same serialized value. No valid real evaluator
   output defect demonstrated; compare type-tagged structures instead if
   this comparator is expected to reject such malformed record shapes.
4. names.mjs final cardinality check is exact for --sealed (80) and
   each fault (1), but nonempty default / --projection-only panels may
   pass if truncated or duplicated. Exact freeze hash/row ledger supplies
   that standing for the measured capture; for standalone future commands,
   bind expected counts and unique start+observer keys, or require and
   independently verify the exact prebound panel hash. As in original
   compare.mjs, pre-entry projection is not a whole-stream authenticity
   check.

No source change or live fault is requested or made by this reader.
