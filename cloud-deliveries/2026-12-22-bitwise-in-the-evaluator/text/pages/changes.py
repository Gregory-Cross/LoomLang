"""The sentences of docs/spec/evaluator that E4 changes. Run: python3 -B changes.py [--check]

Writes CHANGED-SENTENCES.md. Each old text must occur exactly once on its page at the base commit; the script stops if one does not.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PAGES = HERE.parents[3] / "docs/spec/evaluator"
C = [
 ("DIVMOD.md", [
  ("replace", "Use α=a+b, result R, workspace T=b+1+8p, and work schedule γ=8a(b+1)+2R.",
   "Use α=a+b, result R, workspace T=b+1+8p, and with B=b+1 the work schedule γ=2B+2K(3B+1)+2b+3.", "decision 3: the exact count"),
  ("after", "The b=1 positive divisor is one.",
   "Every value formed by the event takes the next number of the run: the quotient, the remainder, then the tuple.", "decision 2"),
  ("replace", "Bring a dividend digit x into a rolling remainder s with 0≤s<d.",
   "Load the first b−1 digits of the dividend into the rolling remainder s at once: as a number they are below 2^(b−1)≤d, so their quotient digits are zero. Then bring in each of the other K digits x, with 0≤s<d before it.", "the schedule that the new price counts"),
  ("replace", "A pass clears the B-digit buffer, visits a rounds and measures or writes at most L low remainder positions.",
   "A pass sets the B digits of the buffer, the two highest to zero and the others to the first b−1 digits of the dividend, makes K rounds and visits the b low remainder positions.", "the same"),
  ("replace", "Since B+a(3B+1) ≤ 4aB+1 and R≥L+4, each pass uses at most 4aB+R reference actions.",
   "So a pass has exactly B+K(3B+1)+b reference actions, reserved subtractions included, and the two passes with the three tuple cells have exactly γ.", "the count is exact, not a bound"),
  ("replace", "With a proved O(p) digit/cursor step, the funded division arm uses O((a(b+1)+R)p) bit operations and a live output shape bounded by R plus T scratch.",
   "With a proved O(p) digit/cursor step, the funded division arm uses O((K(b+1)+R)p) bit operations and a live output shape bounded by R plus T scratch.", "follows from the schedule"),
  ("replace", "Ds is the selected positive-division rate for both arms.",
   "The rate of the arm a≥b is the exact count of the page on the price of division. Ds stays the rate of the arm a<b.", "decision 3"),
  ("after", "Any scheduled intervention follows its supplied stage, with the reservation, origins, committed pair and release recorded by the shared contract.",
   "The size pass and the emission of the arm a≥b each record the ranges dividend a−1..0, divisor b−1..0 of the compare sweeps and, if q>0, divisor 0..b−1 of the subtract sweeps. The arm a<b records dividend a−1..0 for its emission.", "decision 1")]),
 ("DIVMOD-ZERO.md", [
  ("replace", "Attach the quotient slot to the admitted zero, the canonical zero identity the descriptor fixes, and preserve the reached divisor's producer separately.",
   "Attach the quotient slot to the standing constant zero, which the descriptor names and which exists even when no zero was admitted or formed. It is not a value of the run and takes no number. Preserve the reached divisor's producer separately.", "decision 2"),
  ("replace", "The obtained tags, the zero divisor classified by the identity route, and the validated widths a,b.",
   "The obtained tags, the divisor's zero mark, and the validated widths a,b.", "fault 2 of the review"),
  ("replace", "No digit read, exact size pass or emission of a natural is required: the identity route classifies the zero divisor at quote.",
   "No digit read, exact size pass or emission of a natural is required: the zero mark in the divisor's header classifies it at quote.", "the same"),
  ("replace", "M uses the descriptor-fixed canonical zero on the identity route.",
   "The quotient slot uses the standing constant zero. The divisor's own name plays no part.", "the same")]),
 ("B8-RECORDS.md", [
  ("replace", "**PROPOSED · Divisor classification by identity.** For divmod, b≥2 certifies a positive divisor.",
   "**PROPOSED · Divisor classification by a mark.** For divmod, b≥2 certifies a positive divisor.", "a formed zero is value k, so its name cannot carry the test"),
  ("replace", "At b=1 the quote compares a bounded number of bits of the divisor's admitted identity encoding with the canonical zero identity that the descriptor fixes, which exists even when no zero node was admitted or built, and binds the equality or inequality evidence to the obtained divisor.",
   "At b=1 the quote reads the zero mark in the divisor's header, which was recorded when the divisor was admitted or formed, and binds it to the obtained divisor.", "the same"),
  ("replace", "The comparison with the fixed identity establishes which is present.", "The mark establishes which is present.", "the same"),
  ("replace", "The identity premise is scoped to the descriptor.", "The mark is part of the header, as the width is, and needs no name of the divisor.", "the same"),
  ("replace", "The chosen trial readings are M by the canonical identity route, Za, Ds, V, Cw, O2, WK and the frozen observer.",
   "The chosen trial readings are the zero mark, Za, the exact count for a≥b, Ds for a<b, V, Cw, O2, WK and the frozen observer.", "decisions 2 and 3")]),
 ("SHIFT.md", [
  ("replace", "The row leaves their visit order open.", "It reads them from index b−1 down to 0.", "a range needs a direction"),
  ("replace", "Bind the accesses that occur to slot 2 and the size phase with a directed bounded range or a checked reference to equivalent origin evidence.",
   "Bind the accesses that occur to slot 2 and the size phase with a directed bounded range.", "decision 1"),
  ("replace", "The provenance of c is *size pass*; on the header bypass it is *headers*, and the record says that the size pass never ran and gives it no credit.",
   "The provenance of c is *size pass*, shown by the line SizePass. On the header bypass there is no such line, and the quote has the member `header_size` with the basis `headers`, the construction 1 and `size_pass` `unreached`.", "fault 7 of the review"),
  ("replace", "The quote forms neither 2^b nor w, and the exact deficit stays the unevaluated row expression.",
   "The quote forms neither 2^b nor w, and the exact deficit stays the unevaluated row expression, bound in `work_certificate` to the row, the event, both operands and W. The record shows of the price only a, b and a+b.", "fault 6"),
  ("replace", "A left-shift endpoint a+2^(b−1) or a+2^b−1, and its image member, is kept as a tagged expression in (a,b,C): a+2^e+δ with e=b−1 and δ=0, or e=b and δ=−1.",
   "On a certified stop a left-shift endpoint a+2^(b−1) or a+2^b−1, and its image member if it is above 0, is written as 2^power+plus−minus: power b−1 and minus 0, or power b and minus 1, with plus a, and with C added to minus in the image. On every other stop it is a plain number.", "fault 6"),
  ("replace", "Encode a pass's reads by ordered slot, phase and a bounded index range with direction, or a checked reference to equivalent origin evidence.",
   "Encode a pass's reads, of the size pass and of the emission, by ordered slot, phase and a bounded index range with direction.", "decision 1, fault 3")]),
 ("BITWISE.md", [
  ("replace", "Encode a pass's reads by ordered slot, phase and a bounded index range with direction, or a checked reference to equivalent origin evidence.",
   "Encode a pass's reads, of the size pass and of the emission, by ordered slot, phase and a bounded index range with direction.", "decision 1, fault 3")]),
 ("MUL.md", [
  ("after", "Only the second scan fills the staged result.",
   "The first scan reads all digits of both operands and records the ranges 0..a−1 and 0..b−1. The second ends at column c−1 and records the ranges 0..min(a,c)−1 and 0..min(b,c)−1, which are the same unless a factor is 0.", "decision 1; the page gave no form")]),
 ("WRONG-KIND.md", [
  ("replace", "This paired descriptor prices only obtained naturals, obtained tuples and the built-in `option.none` for this dispatch.",
   "This paired descriptor prices obtained naturals, tuples and cases for this dispatch. The same row serves division, both shifts, AND, OR and XOR.", "E3 already prices every case; the row serves all seven")]),
]
HEAD = """# The changed sentences of the evaluator pages

**PROPOSED.** No page is changed by this delivery. The old sentences are quoted from `docs/spec/evaluator/` at commit 9485e685. `changes.py` checks that each one stands there exactly once.

**Scope.** The new sentences are the rule of a4-pair. The old ones stay the rule of b8-pair and of the other trial profiles, whose kept records rely on them. No page is edited: the descriptors of E2 and E3 cite lines of WRONG-KIND, and the digests of these pages are recorded. Every sentence of a page holds for a4-pair too, except where this list gives another one. For every other profile, E1 to E3 included, the page holds as it stands.

**Not touched.** ADD, SUB, COMPARE and CASE speak of contents that are "already interned" only to say that the price does not depend on it. That stays true. Their record forms for a4-pair are in [EDITION.md](../EDITION.md). [CASES-DIVMOD-COMPARE](../../../../docs/spec/evaluator/CASES-DIVMOD-COMPARE.md) has only inputs, so no sentence of it changes. The answers of five of its starts do, see [DIVISION-PRICE.md](../division/DIVISION-PRICE.md), part 4. IMPORTS and the coverage pages tell the history of the earlier trials and stay.
"""


def main():
    out, n = [HEAD], 0
    for page, changes in C:
        text = (PAGES / page).read_text(encoding="utf-8")
        out.append("## %s\n" % page)
        for how, old, new, why in changes:
            if text.count(old) != 1:
                sys.exit("%s: found %d times: %s" % (page, text.count(old), old))
            n += 1
            out.append("**%d.** %s\n\n- Old: %s\n- %s %s\n" % (n, why[0].upper() + why[1:] + ".", old, "New:" if how == "replace" else "Stays, and is followed by:", new))
    data = "\n".join(out)
    path = HERE / "CHANGED-SENTENCES.md"
    if "--check" in sys.argv:
        if path.read_text(encoding="utf-8") != data:
            sys.exit("CHANGED-SENTENCES.md differs")
    else:
        path.write_text(data, encoding="utf-8", newline="\n")
    print("%d changes on %d pages, every old sentence found exactly once" % (n, len(C)))


if __name__ == "__main__":
    main()
