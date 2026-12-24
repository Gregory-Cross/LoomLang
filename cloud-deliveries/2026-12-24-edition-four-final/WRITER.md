# words: the writer refuses in words

**Verdicts**
1. E4 patch of 0557: NOT AS IT STANDS. It ends the crashes that it names, but it also refuses starts whose refusal belongs to the image, and it breaks three kept tests. Rewritten smaller in effect: only what crashed changes. It is in patch 3.
2. Its test: replaced. 285 documents (213 on edition 3's base), every new check has a case that sees it.
3. Hunt: no crash left in emit, prepare and bundle; no start with exit 0 newly refused; same C.
4. E3 patch: `e3-words.patch`, applies to B, c6ef29ca and 875e89ad. Of edition 4's series only 3-compiler collides; `3-after-e3-words.patch` replaces it.

**What was wrong in 0557's E4 patch** (SOURCE, run on the last series with it)
- a1_offer: 7 cases fail (words changed, among them `Subject pool value`, which a1_compare.py matches whole). e3_offer: 5 fail (a selection that is a text, a stop after nothing: the image must refuse them). a4_set: 18 documents fail.
- 8 frozen rows of E2 (gate-base, a selection of another length) have an offer in the table and lost it.
- Python's own words for UTF-8 and a RecursionError for a deep text were left.

**The rule now**: the writer refuses what would stop it. What it could pass on it still passes on, and the image refuses it.

**Faults planted**: 76 checks taken out one at a time on E4, 76 on E3's base, all seen. The test on the last series without the mend: 337 crashes.

**NOT RUN**: Windows, a1_e2_rows.py and a1_e3_rows.py (they need Windows), check_pins.py to its end (it stops at `gcc.exe`, also on the last series), full rows of images.

**Open**
- `a1_bundle.finish` and `generated`, `jumping`, `call_sites` still crash on a malformed document if called with frames and without `bundle` before.
- 718 (E3) and 926 (E4) of 11,000 single changes each still print although the reference says exit 2.
