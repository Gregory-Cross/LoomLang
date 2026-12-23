# Older-rule audit (bounded)
SOURCE: E4-h explicitly names six pages under docs/spec/evaluator, and says they hold for a4-pair in nothing. None of the six is present in the 113-file input manifest. The full text of each, and thus the requested search of its other sentences for missing overrides, is NOT RUN. Exact missing paths:
- docs/spec/evaluator/MUL.md
- docs/spec/evaluator/DIVMOD.md
- docs/spec/evaluator/DIVMOD-ZERO.md
- docs/spec/evaluator/SHIFT.md
- docs/spec/evaluator/BITWISE.md
- docs/spec/evaluator/WRONG-KIND.md
The suffix .md follows the page naming used in the card's headings; exact repository spellings beyond the E4-h names cannot be independently verified within the input set. Other cited but unbound: reference/ocaml/PROGRAM-INPUT.md at the frozen pin; docs/spec/evaluator/SPEC-A3-R3.md (E3-a refers to SPEC-A3-R3.md, precise directory unbound); compiler/m2/a1_compare.py; compiler/m2/CONFORMANCE.md (relative link in E3-g). No browsing or fetching these outside the manifest.

## What is actually bound and compared
SOURCE E3/EDITION.md and E3/descriptor.json; SOURCE E4/EDITION.md E4-a,b,c,e,h and MEMBERS. 
- E3-b prices for 25 rows are incorporated unchanged; E4 explicitly adds 16. The numeric old-row checks use E3-b words separately from descriptor. Structural/pre-entry rows have no price to evaluate.
- E3-b natural-size rule extended to 9 sized rows, with far SHR header exception; named in E4-a and E4-b.
- E3-c one formation/one counter replaced for positive division by three values and three counter advances; named in E4-a and E4-c. E4-c further specifies zero division forms a tuple only; E4-b's patched sentence agrees.
- E3-e Quote with null construction extended; named in override table; E4-b adds symbolic certificates.
- E3-h detailed member table entirely superseded by E4 MEMBERS, including digit_ranges replacing digit_reads. E3-g frames paragraph retained: reference no frame limit and compiled frame limit not part of edition. E4-e explicitly makes other build limits non-edition too. A controlled frame stop never counts as agreement. E4-f uses its own comparison rule.
- E3-a's framing retained; its PI content/trial name rules replaced by E4 reader rules. E4-a expressly restores member order after patch.
- E3-d grounds, reports, order retained except expanded pre-entry screen and live sites rule; E4-d specifies seven new operators screened.
- E3-c names of admitted values and origins superseded or supplemented in E4-c; patch's broad "No other member of an old operation changes" should expressly except these changes.
- E3-e marks after before-quote/hold/commit retained and expanded. E4-e distinguishes buffer/storage from result length and puts the latter in a specified ordering.
- E4-h's descriptions of prior trial pages are read as secondary statements on the new page. They are not independent confirmation that those old pages really say the quoted rules; neither unnamed extra conflicts nor retained sentences in those six can be adjudicated.
INFERENCE: the explicit precedence rule resolves overlapping rules in the sources actually bound; ambiguities listed separately in TEN-FINDINGS are not claims of established contradictions. No owner choice adopted.

## Proposed compact replacement text (where challenge still stands)
1. INPUT retrieval: “Use git show c1f40aeb40467b6e77f950908966bce31647fa67:reference/ocaml/PROGRAM-INPUT.md.”
2. “The grant may omit W or C; each missing one is a ground.”
3. “In binary form, 0 is ["natural",1,"0"] only.”
4. “Text and framed image have their own limits; see E3-a.”
5. “It reports the limit, site and visit if able.”
6. “A truncated final line isn't a record; no later line counts.”
7. “For a controlled frame stop use E3-g's comparison.”
8. “Far shr has no SizePass, not an empty SizePass.”
9. “Other members are unchanged except the changes below.”
10. “These trial pages hold only through rules E3 expressly incorporates.”
These are PROPOSED, not amendments applied to the patch. Some may be unnecessary once independently adjudicated.
