"""Repeats the finds 1 to 3 of NOTES.md with the smallest starts, on images with gcc's sanitizers.  python finds.py"""
import json
import build
import lab
import reader_times as T


def say(name, raw_or_offer, got):
    records = got[1].count(b"\n")
    print(f"{name}: offer {len(raw_or_offer)} bytes, exit {got[0]}, {records} records, {len(got[1])} bytes out, says {got[2].decode().strip()!r}, account {got[3] and got[3]['evidence']}")


# 1. A literal of the program has no entry in the pool.
for edition in (1, 2, 3):
    d = json.loads(T.template(edition))
    d["program"] = {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n0", "sites": {"n0": ["literal", "gone"]}}}}
    raw = (json.dumps(d, separators=(",", ":")) + "\n").encode()
    try:
        offer = lab.offer_of(raw, "ordinary", True)
        say(f"1 E{edition}, literal without an entry", offer, lab.run(lab.build(raw, "gcc-asan")[0], offer))
    except ValueError as e:
        print(f"1 E{edition}: refused before the image: {e}")
# 2. A pre-entry report has no bound on its bytes.
raw = T.template(3)
image, _ = lab.build(raw, "gcc-asan")
offer = lab.offer_of(raw, "ordinary", True)
name = b"c" * 3_900_000
for x in (T.put(T.put(offer, b'"offered":["h0"]', b'"offered":["zz"]'), b'"batch":"', b'"batch":"' + b"b" * 4_100_000),
          T.put(T.put(offer, b'"v0":0', b'"v0":0,"' + name + b'":["case","option",2,2,"v0"]'), b'"builtin_pool":[]', b'"builtin_pool":["' + name + b'"]')):
    say("2 E3, a long name in a report", x, lab.run(image, x))
# 3. The members of the offer in the opposite order.
for edition in (2, 3):
    raw = T.template(edition)
    offer = json.loads(lab.offer_of(raw, "ordinary", True))
    x = (json.dumps(dict(reversed(list(offer.items()))), separators=(",", ":")) + "\n").encode()
    say(f"3 E{edition}, members in the opposite order", x, lab.run(lab.build(raw, "gcc-asan")[0], x))
