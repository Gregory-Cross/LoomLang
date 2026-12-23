"""How much stack does everything take that is not a generated frame?      python3 -B margin.py [windows]
Before the program starts, the entry function's callee paints 512 KiB below it, and afterwards it looks how far down the paint is gone. Runs that stop
at the guard have all their frames open there, so what is left after B is what the runtime and the C library used below the last frame. The margin
assumes 1,048,576 bytes for this and for what lies above the entry. The room above the entry (main, the reading of the offer) is not in it."""
import sys, tempfile
from pathlib import Path
import lab, primes, programs
PAINT = """#pragma GCC diagnostic ignored "-Wuninitialized"
#pragma GCC diagnostic ignored "-Wmaybe-uninitialized"
static __attribute__((noinline)) void paint(void) { volatile unsigned char p[524288]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; }
static __attribute__((noinline)) size_t gone(void) { volatile unsigned char p[524288]; size_t i=0; while(i<sizeof p && p[i]==0xa5) ++i; return sizeof p-i; }
m1_status a1_root(run *r) { paint(); m1_status s=root(r); fprintf(stderr,"USED %zu\\n",gone()); return s; }"""
OLD = "m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }"
if __name__ == "__main__":
    big = programs.start(dict(main=(["x"], ("go", "x")), go=(["x"], ("add", ("go", ("add", "x", "x")), "x"))), 10**4000, "wide")
    cases = dict(chain=programs.chain(80), subject=programs.subject(80), pairs=programs.pairs(80), nothing=programs.nothing(0), wide=big, prime33=primes.document(33))
    for name, d in cases.items():
        data = lab.raw(d)
        offer = lab.a1_emit.prepare(data, "ordinary")[1]
        for system, tool in (("windows", lab.WIN),) if "windows" in sys.argv else (("linux", lab.CC),):
            import windows
            frames = lab.sizes({n: windows.mended(b) for n, b in lab.a1_bundle.bundle(data, "production", None, 0)[0].items()}, tool)
            B, _ = lab.a1_bundle.stack_walk(frames, lab.a1_bundle.generated(data), 64)
            if system == "windows":
                with tempfile.TemporaryDirectory(dir=lab.WORK) as t:
                    units, _ = lab.a1_bundle.bundle(data, "production", None, 0)
                    lab.edited(units, [("program.c", OLD, PAINT)])
                    for n, b in units.items():
                        (Path(t) / n).write_bytes(windows.mended(b))
                    lab.cc([*lab.WIN, "-I", t, *sorted(Path(t).glob("*.c")), "-o", Path(t) / "program.exe"])
                    got = windows.run(Path(t) / "program.exe", offer)
            else:
                got = lab.run(lab.image(data, edits=[("program.c", OLD, PAINT)]), offer)
            used = int(got["err"].split(b"USED ")[1].split()[0])
            print(f"{system} {name}: used {used}, B for 64 frames {B}, so {used - B} for the rest; {lab.ending(got['out'])}", flush=True)
