"""The frozen starts of cases/, with the C functions doing each of the seven operations. Run: python3 -B replay_cases.py FOLDER

This is a model of the runtime's order of steps, not the runtime: the price, then the checks, then the size pass, then the emission, each number
from C. Entry, reads, let, call and the older operations are pages.py's. Every field of checks.json is compared.
"""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cases")]
import build
import make_cases
import pages
from pages import DIVMOD, OPS, bits, h, natural


def event_by(program):
    old = pages.event

    def event(op, x, y, W, C):
        if op not in OPS or not (natural(x) and natural(y)):   # a wrong kind has no digits: its price is two headers and one
            return old(op, x, y, W, C)
        line = "%d %d %d %x %x\n" % (OPS.index(op), bits(W), 0, x, y)
        made = subprocess.run([str(program), str(len(line) + 9)], input=line, capture_output=True, text=True, check=True)
        head, *more = made.stdout.strip().split("|")
        head = head.split()
        status = int(head[0])
        a, b, stop = bits(x), bits(y), dict(debit=(0, 0), result=None)
        kinds = {0: "set", 1: "interval", 2: "point-interval"}

        def widths(form, lo, hi):
            if form == 0:
                return pages.width_set("set", lo, hi)
            if op == "or" or op in ("and", "xor") and (a == b) == (op == "and"):
                return pages.width_set("set", lo)
            return dict(kind=kinds[form], lower=lo, upper=hi, **(dict(point=1) if form == 2 else {}))
        if status == 1:
            S = widths(int(head[1]), a + 2 ** (b - 1), a + 2 ** b - 1)
            D = pages.image(S, C)
            return dict(row=op + ".natural", price=dict(a=a, b=b), S=S, phase="WorkCheck", outcome="work", request=[None, None], deficits=[None, None],
                        certificate=dict(b=b, W=W, exponent=b - 1), D=D, minimum=D[0][0], status=pages.status(D), **stop)
        assert status == 0
        row, p, R, T, gamma, w, c, form, lo, hi = map(int, head[1:])
        price = dict(a=a, b=b, alpha=a + b, p=p, R=R, T=T, gamma=gamma)
        if row > 1:
            price.update(K=max(1, a - b + 1), L=min(a, b))
        assert w == a + b + R + T + gamma
        out = dict(row=op + (".natural" if row == 0 else (".zero", ".short", ".funded")[row - 1]), price=price, S=None if c else widths(form, lo, hi))

        def results():
            numbers = [int(t, 16) for t in more[1].split() if ":" not in t and t != "-"]
            return ("tuple", *numbers) if op == DIVMOD else numbers[0]
        if c:
            out.update(request=[w, c], deficits=[max(0, w - W), max(0, c - C)])
            if w > W or c > C:
                return dict(out, phase="PairCheck", outcome="work" if w > W else "construction", **stop)
            answer = ("tuple", 0, x) if row == 1 else results()   # the zero divisor selects its two fields
        elif w > W:
            D = pages.image(out["S"], C)
            return dict(out, phase="WorkCheck", outcome="work", request=[w, lo if lo == hi else None], D=D, minimum=D[0][0], status=pages.status(D),
                        deficits=[w - W, D[0][0] if D[0][0] == D[-1][1] else None], **stop)
        else:
            c = int([t for t in more[0].split() if ":" not in t][0])
            out.update(request=[w, c], deficits=[0, max(0, c - C)])
            if c > C:
                return dict(out, phase="ConstructionCheck", outcome="construction", reads=[pages.reads(op, x, y)[0], None], **stop)
            answer = results()
        return dict(out, phase="Commit", outcome="return", debit=(w, c), result=answer, reads=list(pages.reads(op, x, y)))
    return event


def replay(program):
    checks = json.loads((HERE.parent / "cases/checks.json").read_text(encoding="utf-8"))["examples"]
    frozen, pages.event = pages.event, event_by(program)
    try:
        for name, row in checks.items():
            document = json.loads((HERE.parent / "cases" / row["file"]).read_text(encoding="utf-8"))
            got = make_cases.expectation(name, document)
            assert got == {k: v for k, v in row.items() if k not in ("file", "sha256")}, (name, got, row)
    finally:
        pages.event = frozen
    return len(checks)


if __name__ == "__main__":
    print("frozen starts that the C functions give again:", replay(build.build(Path(sys.argv[1]) / "replay")))
