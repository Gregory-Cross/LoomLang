"""names.py TREE: right images with every kind of name go through the reread, and the wrong neighbour of each doesn't."""
import copy, sys, random, time
from pathlib import Path
T = Path(sys.argv[1]); sys.path[:0] = [str(T / "compiler/m2/machine"), str(T / "compiler/m2/development")]; sys.dont_write_bytecode = True
import a1_emit, calls, writer_refusal as W
names = ["d", "NULL", "first", "nodes", '"', '\\', '\\101', '",', '"},{"', "};", "a\nb", "\r", "\t", "\x7f", "é", "漢", "😀", " ", "  ", "'", "%s", "%", "??/", "/*", "//", "{", "}", "0", "-", "_", "x" * 20000, "é" * 5000, "\u2028", "\x01", "a,b", "\\", "\\\\", "static const image program={"]
random.seed(1); names += ["".join(random.choice([chr(random.randrange(32, 0x250)), random.choice("{},;%'/?01")]) for _ in range(12)).replace(".", "") for _ in range(400)]
ok = out = refused = 0; why = {}
real = calls.print_image
def start(profile, e, p, c, report):
    d = W.sound(profile); f = d["program"]["definitions"]["f"]
    if e == "f": e = "f0"
    body = dict(r=["local", f"{e}.{p}"]) if not report else dict(r=["case", "none", 0, "b"], b=["literal", "x"])
    d["program"] = dict(entry=e, definitions={e + "x": f, e: dict(parameters=[p], root="r", sites=body)}); d["selection"] = [e, "r", 1]
    c = c if not set(c) & set(".(),⟨⟩") else "c"
    d["declarations"] = [[c, 2], [c + "x", 3]]
    return a1_emit.written(d)
for n in names:
    for profile in W.LATER:
        for report in (False, True):
            raw = start(profile, n, n, n, report)
            calls.print_image = lambda *a, **k: None
            try: a1_emit.emit(raw, "production"); plain = None
            except ValueError as x: plain = str(x)
            calls.print_image = real
            try: a1_emit.emit(raw, "production"); now = None
            except ValueError as x: now = str(x)
            assert plain == now, (n[:50], profile, report, plain, now)
            ok += now is None; out += now is not None
            if now: why[now[:60]] = why.get(now[:60], 0) + 1
            if now is None:  # the entry gets the name of the other definition, which begins alike; then the binder too
                def wrong(source, data, entry, binder, *a, **k): real(source, data, entry + "x", binder, *a, **k)
                calls.print_image = wrong
                try: a1_emit.emit(raw, "production"); raise SystemExit("not refused")
                except ValueError as x: refused += "Print" in str(x)
                calls.print_image = real
print(ok, "right images accepted,", out, "refused with and without the reread:", why, "; wrong neighbour refused:", refused)
