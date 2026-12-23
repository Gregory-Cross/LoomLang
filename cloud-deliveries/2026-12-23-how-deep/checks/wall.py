"""The other wall: a record may have 4,000,000 bytes, and it names every operation that waits, so deep records are long.     python3 -B wall.py
Built with a smaller wall, a run meets it at every kind of line. It must end with exit 3 and words of its own, after whole lines that are the evaluator's, and give all back.
The limit of open calls is 30 here, and the program would need 42, so the largest walls let the run go on to the guard."""
import collections
import lab, programs
from make_deep import waits

if __name__ == "__main__":
    for name, d in dict(chain=programs.chain(40), waits=waits(40), subject=programs.subject(40)).items():
        data = lab.raw(d)
        whole, offer = lab.reference(data)["out"], lab.a1_emit.prepare(data, "ordinary")[1]
        free = lab.run(lab.image(data, depth=30), offer)
        lines = free["out"].splitlines(keepends=True)
        assert lab.ending(free["out"]) == dict(cause="stack guard")
        stop = next(i for i, x in enumerate(lines) if x not in whole and b"HostStop" in x)
        longest = max(map(len, lines))
        seen = collections.Counter()
        walls = sorted({1500, 2500, longest // 2, longest * 3 // 4, len(lines[stop - 1]) - 1, len(lines[stop]) - 2, len(lines[stop]) - 1, len(lines[stop]), longest - 1, longest, longest + 1, longest + 200})
        for wall in walls:
            for mode in lab.MODES:
                got = lab.run(lab.image(data, mode, depth=30, defines=["-DA1_RECORD_BYTES=%d" % wall]), offer)
                n = got["out"].count(b"\n")
                whole_lines = got["out"].endswith(b"\n") or not got["out"]
                right = lab.closed(got["live"]) and whole_lines and (
                    got["exit"] == 0 and got["out"] == free["out"] or got["exit"] == 3 and whole.startswith(got["out"]) and n <= stop or
                    got["exit"] == 3 and n > stop and free["out"].startswith(got["out"]))
                seen[("right" if right else "WRONG", got["exit"], got["err"].decode().strip())] += 1
                if not right:
                    print("   ", name, wall, mode, got["exit"], got["err"], n, stop, got["live"])
        print(name, len(walls), "walls:", dict(seen), flush=True)
