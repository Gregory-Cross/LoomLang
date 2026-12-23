"""What to keep of a record that nobody wants to keep whole.
    PROGRAM ... | keep.py note [STRETCH] > NOTE.json       lines, bytes, digest of all, digest of each stretch of STRETCH lines (10,000), the last line
    PROGRAM ... | keep.py stretch NOTE.json K > LINES      reads a run made again, gives stretch K and ends 0 only if it has the kept digest
It holds one line at a time, or in the second use one stretch."""
import hashlib, json, sys
sys.dont_write_bytecode = True


def note(stream, size=10000):
    whole, part, digests, lines, n, last = hashlib.sha256(), hashlib.sha256(), [], 0, 0, b""
    for line in stream:
        whole.update(line); part.update(line); lines += 1; n += len(line); last = line
        if lines % size == 0:
            digests.append(part.hexdigest()); part = hashlib.sha256()
    if lines % size:
        digests.append(part.hexdigest())
    return dict(lines=lines, bytes=n, sha256=whole.hexdigest(), stretch=size, stretches=digests, last=last.decode(), whole=last.endswith(b"\n"))


if __name__ == "__main__":
    if sys.argv[1] == "note":
        print(json.dumps(note(sys.stdin.buffer, *map(int, sys.argv[2:]))))
    else:
        kept, k = json.load(open(sys.argv[2])), int(sys.argv[3])
        lines = [l for i, l in enumerate(sys.stdin.buffer) if i // kept["stretch"] == k]
        if hashlib.sha256(b"".join(lines)).hexdigest() != kept["stretches"][k]:
            sys.exit("stretch %d of this run is not the kept one" % k)
        sys.stdout.buffer.write(b"".join(lines))
