From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T04:04:47-06:00

# Dot card 0367 · Loom · Counting the holes of a shape, with evidence

**Why.** A shape glued from points, edges and triangles has numbers that tell a sphere from a ring and a ring from a Klein bottle. They come from integer matrices in normal form, which you can already check with evidence. This makes a picture out of algebra, and it shows an answer that fractions would miss: the twist of the Klein bottle.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/OUTPUT_BINDINGS.json` | `02ea2ccd988fd733055e45419258b74afa8a48114f44b28a120132427183adb5` | your integer matrices in normal form; your branch `dot/0354-integer-matrices-in-normal-form` at `20d216a95e0e00b9d107ebb5502d238cebceefce` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A checker in edition 3: a list of triangles, edges and points, and the normal forms with their change matrices. It checks that the list is a shape at all, that the boundary of a boundary is zero, and the forms; it returns the number of pieces, rings and hollows, and the twists.
2. The proofs with every case: a shape without triangles, single points, several pieces, the empty shape. Which facts do you take from a source? Name it and open it.
3. The price as a function of the numbers of points, edges and triangles, proved as a bound, then compared with runs.
4. Ten shapes, among them sphere, ring, Klein bottle and the projective plane with six points, up to the largest that fits ten million work.
5. At least 200 wrong certificates, at least half of them for claims that are false.
6. A page of at most 80 lines with one picture, for a reader who likes shapes and has forgotten matrices.

**Give.** Branch `dot/0367-holes-in-a-surface` from the base, holding only `dot-deliveries/2026-12-23-DOT-0367-HOLES-IN-A-SURFACE/`: REPORT.md with the verdict and its limits first, the checker, the proofs, the shapes, the prices, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It counts one shape by hand and tries to get a ring accepted as a sphere.
