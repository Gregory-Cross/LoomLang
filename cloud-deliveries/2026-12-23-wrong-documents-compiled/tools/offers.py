"""python3 offers.py      faults that only an offer can have, sent to the images of the right starts. Each has its right sister, which runs"""
import json, sys
import compare, rig, wrong_documents as docs

wrong = 0
for name in docs.RIGHT:
    images, subject = compare.right(name)
    base = compare.by_hand(docs.RIGHT[name], subject, "ordinary")
    s = lambda old, new: base.replace(old.encode(), new.encode(), 1)
    late = name[:2] in ("a2", "a3")
    offers = [("format M1", s("M2-offer-1", "M1-offer-1"), 2), ("format M2-offer-2", s("M2-offer-1", "M2-offer-2"), 2), ("observer Ordinary", s('"observer":"ordinary"', '"observer":"Ordinary"'), 2),
              ("observer empty", s('"observer":"ordinary"', '"observer":""'), 2), ("subject one digit off", s(subject, subject[:-1] + ("0" if subject[-1] != "0" else "1")), 2),
              ("subject in capitals", s(subject, subject.upper()), 2), ("no subject", s(f'"subject":"{subject}",', ""), 2), ("no format", s('"format":"M2-offer-1",', ""), 2), ("no observer", s(',"observer":"ordinary"', ""), 2),
              ("the program", s('"format"', '"program":{},"format"'), 2), ("no line feed", base[:-1], 2), ("two line feeds", base + b"\n", 2), ("a line feed inside", s(",", ",\n"), 2), ("nothing", b"", 2), ("one line feed", b"\n", 2),
              ("two offers", base + base, 2), ("another edition's member", s('"format"', ('"builtin_pool":[]' if not name.startswith("a3") else '"reading":"metered"') + ',"format"'), 2),
              ("blanks between", s(",", " ,\t"), 0 if late else 2), ("a carriage return at the end", base[:-1] + b"\r\n", 0 if late else 2)]
    for what, offer, want in offers:
        for mode in rig.MODES:
            got = compare.child(images[mode], offer)
            if got[0] != want or not got[4]:
                wrong += 1
                print("BAD", name, mode, what, "wanted exit", want, "got", got)
print(len(offers) * len(docs.RIGHT) * 2, "runs,", wrong, "bad")
