"""python3 reasons.py RESULT.jsonl     where both refuse: for the same reason, for another one, or by a Python error of the writer

SAYS gives for each text of the compiled side the rules that it can mean. A text such as "invalid M1-offer-1 envelope" can mean many. Same reason: the rule that
the document breaks is among them. The table was written by reading a1_emit.py, calls.py, choices.py, a2_subject.py, child.c and a1_runtime.c."""
import json, re, sys
from collections import Counter, defaultdict
S = lambda *ns: {"S%02d" % n for n in ns}
G = lambda *ns: {"G%02d" % n for n in ns}
T = lambda *ns: {"T%02d" % n for n in ns}
FORM = S(21, 22, 23, 24, 25, 26, 27)
SAYS = [
    (r"a literal without an entry", G(32) | S(27)), (r"Name leaf", G(30)), (r"form of a rule", S(24)), (r"site count", S(23) | G(29)), (r"Read unary call", G(33)), (r"call that fits", G(33, 34)),
    (r"envelope", S(*range(1, 21), 28, 29) | T(*range(1, 12)) | G(10, 18, 21)), (r"image or offer", S(4, 6, 13, 15) | G(2, 4, 5, 6, 7, 11, 12) | {"F03"}),
    (r"catalogue: a slot", G(13)), (r"contains itself", G(14)), (r"hold one value|hold one natural", G(15)), (r"a handle names|child: catalogue$", G(13, 15, 17, 32)), (r"reserved label", G(19)), (r"walk of the admitted", G(38)),
    (r"pre-entry faults", {"F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10", "F11", "F12", "F13"}), (r"live primitive operand", G(39)),
    (r"escaped string", T(1)), (r"control character", T(2)), (r"codec can't|surrogates", T(3)), (r"Unterminated", T(4)), (r"numeral|number ", T(5, 6) | S(16, 17, 20, 27, 28)), (r"Expecting|Extra data|Illegal trailing|BOM", T(4, 5, 6, 9, 10, 11)), (r"duplicate key", T(7)), (r"nesting", T(8)),
    (r"E\d members$|reserved$", S(1, 2, 7, 8, 9, 10, 11, 12)), (r"E\d context", S(4, 13) | G(4, 5, 6)), (r"declarations|Choice form of a declaration", S(1, 20) | G(20, 21) | T(6)), (r"Choice name", G(21)), (r"offered handle", S(18) | G(18)), (r"builtin pool", S(9)),
    (r"^reading", S(10) | G(7, 10)), (r"unary definition|entry with one parameter|Read parameter|Read zero arity|Price zero", S(23) | G(8, 23)), (r"pool value", S(28, 29) | G(13, 14, 16) | T(6, 8)),
    (r"atom$|descriptors$", S(4, 5, 19, 24, 27, 28) | T(6)), (r"identifier", S(21, 23, 27) | G(22, 24, 25, 26, 33)), (r"entry with one body", G(22, 23)), (r"entry", S(21) | G(22)), (r"names$|names of rule", S(23, 25) | G(24, 25, 26, 36)), (r"two things|reserved formal|reserved site|equals site|duplicate parameter|Subject binder$|equals parameter", G(25, 26)),
    (r"child", FORM | G(27, 28) | T(8, 9)), (r"repeated|two parents", S(27) | G(28)), (r"disconnected|nothing reaches", G(28, 29) | S(27)), (r"binder|is not the name of one", S(23, 24, 25, 27) | G(28, 30, 31, 36)), (r"literal|reference", G(32) | S(27)), (r"callee|call target", G(33) | S(27)),
    (r"arity", G(33, 34) | S(23, 26, 27)), (r"members|root and rules|Read definition", FORM | G(22, 35)), (r"pattern", S(24, 25) | G(37)), (r"form|kind|parts|leaf|primitive|let children|analysis not supported|unpack", S(23, 26, 27) | G(7, 35) | T(9)), (r"rule", S(24)), (r"argument|parameter", S(23) | G(23, 25))]


def said(row):
    text = row["write"] or row["emit"]
    return re.sub(r"^(refuses|breaks): ", "", text) if text else "/".join(sorted({g[3] for g in row["whole"].values()}))


count, other = Counter(), defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    if not r["verdict"].startswith("both refuse"):
        continue
    words = said(r)
    if (r["write"] or r["emit"]).startswith("breaks"):
        count["a Python error of the writer"] += 1
        continue
    hit = next((rules for pattern, rules in SAYS if re.search(pattern, words)), None)
    key = "no line in SAYS" if hit is None else "the same reason" if r["rule"] in hit else "another reason"
    count[key] += 1
    if key != "the same reason":
        other[key, r["rule"], re.sub(r"[ :]?\S*\d\S*", " _", words)[:60], r["ref"]["ordinary"][3][:80]].append(r["start"] + ": " + r["what"][:60])
print(dict(count))
for k, v in sorted(other.items()):
    print("|", " | ".join(k), "|", len(v), "|", v[0])
