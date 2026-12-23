# Independent owner-only read
Input OWNER.md verified against the assigned SHA-256. No technical definition or other artifact has been consulted at this stage.

1. Yes. Each row begins with a paid header, then earns the right to add each slot by paying at the moment the corresponding element is available. No up-front reservation of all slots. I understand the empty-row quote as one on both axes, excluding prerequisite reads.
2. Yes. A paid row header allocates a distinct logical identity promptly; even if the row never becomes a returned value, the allocated number is not recycled. The one-position example seems to allocate row identity before its first index identity.
3. Yes. The loop has three stable checkpoint identities for initialization, starting each iteration, and appending its output. Their visit counts can be followed independently; a second iteration should not be confused with a second payment at a combined site.
4. Yes. The reported source of the answer identifies its producing payment, not necessarily the most recently committed event. A row points to its most recent append or its header when empty; a last loop points to its last body's producer, or the seed producer when empty. An invalid count points to the count producer even after the seed has been obtained.
5. Yes. A last-value loop has an obligatory seed. Seed absence is a structural error before execution, even with a positive count; zero iterations can therefore return the supplied seed.
6. Yes. Count, seed and body have explicit roles and the result mode is part of the form. Index and optional carry bind only in the body, so an inner body can distinguish and refer to an outer index through its separate name.

## Unclear to me, owner prose alone
- Whether a one-place row's 'number 1' is a global construction identity within one run or only a local example; what happens if input reads already allocate identities?
- Whether checkpoints are selected before charging or afterward, and what one checkpoint's visit counter includes on a refusal.
- Whether 'non-number' means only a dynamic value of the wrong sort or includes malformed count syntax; exactly when the seed is evaluated relative to count rejection.
- Whether the optional seed and carry are allowed together in row mode, and whether a present seed without a carry has a purpose. The example does not say whether names may shadow one another.
- The fees for turn, append, and nonempty rows are not individually specified in this owner explanation, so it is not a complete executable price definition.
- This is a set of six proposed choices, not evidence they have been adopted or implemented.
