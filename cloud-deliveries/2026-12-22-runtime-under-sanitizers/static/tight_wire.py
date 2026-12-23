"""The reader of the offer (child.c) in the three editions, over a buffer of exactly the text's size.
LOOM_LAB=<scratch> python3 tight_wire.py CONFIG [--plant]
Each offer is cut after each byte, and each byte is changed to one of nine others in turn. With --plant the reader looks one byte too far."""
import collections, sys, time
from concurrent.futures import ThreadPoolExecutor
from m1_lab import TIGHT, lab
STARTS = ("E1/mixed/MR-example.json", "E1/mixed/MIX4.json", "E2/mixed/LC1u.json", "E3/mixed/BareArg.json", "E3/mixed/ZeroNew.json")
PLANT = ("child.c", "return w->next == w->end ? EOF : *w->next;", "return w->next == w->end + 1 ? EOF : *w->next;")


def main(config, plant):
    bad = 0
    for path in STARTS:
        begun, kinds, first = time.time(), collections.Counter(), None
        raw = (lab.M2 / "editions" / path).read_bytes()
        image, _ = lab.build(raw, config, edits=[TIGHT] + [PLANT] * plant)
        offer = lab.offer_of(raw, "linked-exact", True)
        cases = [offer] + [offer[:k] for k in range(len(offer))] + [offer[:k] + bytes([b'"\\\xe2\x00}9[, '[k % 9]]) + offer[k + 1:] for k in range(len(offer))]
        with ThreadPoolExecutor(2) as pool:
            for text, got in zip(cases, pool.map(lambda t: lab.run(image, t), cases)):
                v = lab.verdict(got)
                kinds["FAULT" if v else f"exit {got[0]}"] += 1
                first = first or v
        bad += kinds["FAULT"]
        print(config, path, dict(kinds), first and first[:160], f"{time.time()-begun:.0f} s", flush=True)
        if plant and bad:
            return 0
    return bad if not plant else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--plant" in sys.argv) > 0)
