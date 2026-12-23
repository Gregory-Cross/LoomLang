"""One evaluator for each way of being wrong (W) or of being right in an unusual manner (R). The way is the name of the program's folder entry."""
import os, subprocess, sys, time, json
way = os.path.basename(sys.argv[0])[:-3]; ref, *args = sys.argv[1:]
def right(raw=None):
    raw = sys.stdin.buffer.read() if raw is None else raw
    p = subprocess.run([ref, *args], input=raw, capture_output=True); return p.returncode, p.stdout, p.stderr
def give(c, o, e, end=True):
    sys.stdout.buffer.write(o); sys.stdout.buffer.flush(); sys.stderr.buffer.write(e); sys.stderr.buffer.flush()
    if end: os._exit(c)
if way == "W-killed-after-writing":
    c, o, e = right(); give(c, o, e, False); os.kill(os.getpid(), 9)
if way == "W-a-child-writes-more-later":
    c, o, e = right(); give(c, o, e, False)
    if os.fork() == 0:
        time.sleep(0.05); os.write(1, b"{}\n"); os._exit(0)
    os._exit(c)
if way == "W-byte-order-mark":
    c, o, e = right(); give(c, b"\xef\xbb\xbf" + o if o else o, e)
if way == "W-nul-at-the-end":
    c, o, e = right(); give(c, o + b"\0" if o else o, e)
if way == "W-members-in-another-order":
    c, o, e = right()
    give(c, b"".join(json.dumps(dict(reversed(json.loads(l).items())), ensure_ascii=False, separators=(",", ":")).encode() + b"\n" for l in o.splitlines()), e)
if way == "W-refuses-with-a-line-feed-on-output":
    c, o, e = right(); give(c, o or b"\n", e)
if way == "W-exit-0-for-refusals":
    c, o, e = right(); give(0, o, e)
if way == "W-exit-3-for-reports":
    c, o, e = right(); give(3 if b'"pre-entry"' in o else c, o, e)
if way == "W-one-formed-name":                     # only a name in one kind of line
    c, o, e = right(); give(c, o.replace(b'"subject_reference":["formed",2]', b'"subject_reference":["formed",1]'), e)
if way == "W-ordinary-counts-selection":           # refuses a zero visit for ordinary too
    raw = sys.stdin.buffer.read()
    args[1] = "linked-exact" if b',0],"start"' in raw else args[1]
    c, o, e = right(raw); give(c, o.replace(b"linked-exact", b"ordinary") if args[1] != sys.argv[3] else o, e)
if way == "R-closes-input-late-and-writes-slowly":
    c, o, e = right()
    for i in range(0, len(o), 40000): os.write(1, o[i:i+40000]); time.sleep(0.001)
    give(c, b"", e)
if way == "R-needs-two-seconds":
    time.sleep(2); give(*right())
if way == "R-leaves-a-helper-in-another-session":
    c, o, e = right(); give(c, o, e, False)
    if os.fork() == 0:
        os.setsid(); n = os.open("/dev/null", 2); [os.dup2(n, i) for i in (0, 1, 2)]; time.sleep(3); os._exit(0)
    os._exit(c)
if way == "R-words-with-CR-LF":
    c, o, e = right(); give(c, o, e.replace(b"\n", b"\r\n"))
if way == "R-asks-for-its-home":
    os.environ["HOME"]; give(*right())
