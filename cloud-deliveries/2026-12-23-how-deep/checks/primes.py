"""The certificate for a prime of N digits, as the contributor's card 0435 writes it: old compiler (LOOM_OLD) against new (LOOM_TREE) and the evaluator.
python3 -B primes.py DIGITS .. [observer=linked-exact]      The programs come from LOOM_DOT/0435 (checker.py writes them, run.py finds the witnesses)."""
import copy, hashlib, json, os, subprocess, sys
import lab
sys.path.insert(0, str(lab.DOT / "0435"))
import checker as S, run as R


def certificate(digits):
    """The chain of the card for this size: each prime rests on the one before, so a shorter chain is a prefix."""
    rows, q = [], 2
    for n in (3, 7, 43):
        k = (n - 1) // q
        rows.append([n, k, R.witness(n, q, k)]); q = n
    if digits <= 2:
        return rows[:digits + 1], rows[digits][0]
    chain, _ = R.chain()
    longest, _ = chain[max(chain)]
    for n, k, a in longest[3:]:
        rows.append([n, k, a])
        if len(str(n)) == digits:
            return copy.deepcopy(rows), n
    for d in (300,):
        q = rows[-1][0]; k = (10**(d - 1) - 1 + q - 1) // q; k += k % 2
        while (a := R.witness(k * q + 1, q, k)) is None:
            k += 2
        rows.append([k * q + 1, k, a])
    return rows, rows[-1][0]


def document(digits, profile="a4-pair"):
    p = S.Program(profile); p.prime()
    d = p.document(list(certificate(digits)), "prime%d" % digits); d["batch"] = "HD"
    return d


if __name__ == "__main__":
    observer = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("observer=")), "ordinary")
    for n in [int(a) for a in sys.argv[1:] if a.isdigit()]:
        data = lab.raw(document(n))
        program, meta = lab.image(data, full=True)
        got = lab.run(program, lab.a1_emit.prepare(data, observer)[1], timeout=300)
        print(f"{n:4} digits, {observer}: D {meta['stack']['D']} B {meta['B']} T {meta['T']} | compiled {got['seconds']:.2f} s, exit {got['exit']}, {lab.ending(got['out'])}, "
              f"{got['out'].count(bytes([10]))} lines, {len(got['out'])} bytes, account closes: {lab.closed(got['live'])}", flush=True)
        if "alone" in sys.argv:
            continue
        ref = lab.reference(data, observer, timeout=900)
        print(f"     evaluator {ref['seconds']:.2f} s, {lab.ending(ref['out'])}, SHA-256 {hashlib.sha256(ref['out']).hexdigest()[:16]}, whole record equal: {ref['out'] == got['out']}", flush=True)
