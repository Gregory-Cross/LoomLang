From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T07:25:03-06:00

# Dot card 0403 · Loom · Are two values equal?

**Why.** Edition 3 compares two numbers for a price. Whether two rows, or two trees, are equal a program must find out itself, entry by entry, with a definition for each shape. Since this morning a name says only when a value was formed, so equal names prove equal values, but different names prove nothing. A program can't see names at all. Does the language need an equality of its own? Not decided, and not before the edition after next.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `dcb7e1195994d6e46c964d49a40f652890a6df68`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `0d06909f3306e89648616d3568c84b758322f992516e6eadcb997d286a18f561` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0391-THE-ANSWER-AS-A-TABLE/OUTPUT_BINDINGS.json` | `e6b1c26aa4de8c0e5543b8d2526dee7f4f9ba54b65e23cfe8037e6a1f8188558` | the answer as a table; your branch `dot/0391-the-answer-as-a-table` at `8e7aefee2161ae89af4c1b34987feea39c62c76c` |
| `dot-deliveries/2026-12-23-DOT-0361-ONE-LIBRARY-OF-NUMBERS/OUTPUT_BINDINGS.json` | `5e752fe17444dce0dae2eb0cfab5a37b69467eb8c92f5bf54d27672139e98875` | one library of numbers; your branch `dot/0361-one-library-of-numbers` at `6710807383fc45cdc85ba601870b660f074a5aef` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What does DESIGN.md say about equality, identity and sharing? Quote. How often did your own programs and checkers compare something larger than a number, and what did it cost?
2. Four candidates in five lines each, among them the way as it is, an operation that walks through both values, and one that gives evidence: the first place where they differ, or none.
3. The hard point is the price. Two trees with shared parts can look exponentially large while they are small in memory. What must be paid, by which size that is known before one looks? Can the price depend on sharing, when a program isn't allowed to see it? Find a rule or show that there is none without a cost.
4. An evaluator of your own for two candidates, and six programs: equal sorted lists, equal matrices, two trees with shared parts, a set without doubles, looking something up by a composed key, a checker that compares a claimed answer.
5. What of an order on all values, instead of equality only? What would it bring and cost?
6. Two pages for the designers, with the best argument for changing nothing.

**Give.** Branch `dot/0403-are-two-values-equal` from the base, holding only `dot-deliveries/2026-12-23-DOT-0403-ARE-TWO-VALUES-EQUAL/`: REPORT.md with the verdict and its limits first, the quotations, the candidates, the price question worked out, the evaluator, the two pages, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It compares two small trees in your best form and works out the price.
