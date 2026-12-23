"""python3 compare.py OUT.jsonl [START ...]      every wrong document of docs.py, the evaluator beside the whole compiled way and each station alone

LOOM_WORK, LOOM_EVALUATOR and LOOM_M2 as in rig.py. For each document one line:
  ref    the evaluator's answer for each observer: [exit, kind, sha256, message]
  write  what a1_emit.prepare says to it, emit  what a1_bundle.bundle says: "" (takes it), "refuses: words" or "breaks: a Python error"
  whole  if both take it: for each mode and observer what its own image answers to its own offer
  hand   an offer written without the writer, with the subject of the right start, sent to the image of the right start. None: no offer can show the fault
  gate   what the gate's own reader says to that offer, and then its resolver to the program (editions 2 and 3)"""
import hashlib, json, sys, time
from pathlib import Path
import rig
from rig import a1_bundle, a1_emit
import wrong_documents as docs
sys.path.insert(0, str(rig.M2 / "integration"))
import p2_receive, p2_receive_e3, p2_resolve  # noqa: E402

sha = lambda b: hashlib.sha256(b).hexdigest()[:16]


def says(work):
    try:
        work()
        return ""
    except ValueError as e:
        return "refuses: " + str(e)[:200]
    except (KeyError, TypeError, AttributeError, IndexError, RecursionError, AssertionError) as e:
        return "breaks: " + type(e).__name__ + " " + str(e)[:80]


def key_of(data, name):
    """The purchase key that fits the document, or that of the right start if the document has none."""
    try:
        d = json.loads(data.decode("utf-8"))
        k = d["fixture_key"] if type(d.get("fixture_key")) is str else d["batch"] + "/" + d["start"]
        k += "/" + d["reading"] if type(d.get("reading")) is str else ""
        if "\0" not in k:
            return k
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        pass
    s = docs.RIGHT[name]
    return s.get("fixture_key", "B/S") + ("/metered" if "reading" in s else "")


def evaluator(data, key, observer):
    import subprocess
    p = subprocess.run([rig.EVALUATOR, key, observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=60)
    kind = "refuses" if p.returncode else json.loads(p.stdout.splitlines()[-1])["kind"]
    return [p.returncode, kind, sha(p.stdout) if not p.returncode else "", p.stderr.decode("utf-8", "replace").strip()[:200]]


def child(image, offer):
    code, out, err, live = rig.run(image, offer)
    kind = "refuses" if code == 2 and not out else json.loads(out.splitlines()[-1])["kind"] if code == 0 and out else "stops"
    clean = live is not None and live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["final_acquired"] == live["final_released"]
    return [code, kind, sha(out) if code == 0 else "", err.decode("utf-8", "replace").strip()[:200], clean]


def by_hand(doc, subject, observer):
    """The offer that this document would give, if nobody looked at it. None: its top is no object."""
    doc = doc if isinstance(doc, docs.Doc) else docs.Doc(doc)
    if type(doc.body) is not dict:
        return None
    body = {k: v for k, v in doc.body.items() if k != "program"}
    tail = dict(format="M2-offer-1", subject=subject, observer=observer)
    if any(isinstance(k, str) and k in tail for k in body):
        body = {**{k: v for k, v in body.items() if k not in tail}, docs.Raw(json.dumps(next(k for k in body if k in tail)).encode()): "x"}
    return docs.raw(docs.Doc({**body, **tail}, doc.before, doc.after), True)


def gate(name, offer, start):
    if docs.edition(name) == 1:
        return None
    e3 = docs.edition(name) == 3
    receive, kind = (p2_receive_e3, p2_receive_e3.Offer) if e3 else (p2_receive, p2_receive.Offer)
    found = None
    if offer is not None:
        found = receive.read(offer)
        if type(found) is not kind:
            return "reader: " + type(found).__name__ + " " + str(getattr(found, "reason", ""))
    try:
        program = p2_resolve.resolve(start, docs.RIGHT[name]["context"]["descriptors"]["profile"], p2_resolve.Budget(10_000_000, 100_000_000))
    except Exception as e:  # noqa: BLE001  whatever it raises withholds the offer
        return "resolver: " + type(e).__name__ + " " + str(e)[:120]
    found = receive.read(by_hand(docs.RIGHT[name], "0" * 64, "ordinary")) if found is None else found
    answer = receive.judge(found, program.entry, program.definitions)
    if type(answer) in (p2_receive.Refusal, p2_receive_e3.Unsupported, p2_receive.Several):  # Several is sent. The image then refuses with the same number
        return "judge: " + type(answer).__name__ + " " + str(getattr(answer, "reason", getattr(answer, "form", getattr(answer, "count", ""))))
    return ""


def right(name):
    """The right start runs in the evaluator and in both images, with equal records. This is what makes a refusal of its sisters count."""
    data = docs.raw(docs.RIGHT[name], True)
    images, subject = {}, None
    for mode in rig.MODES:
        images[mode] = rig.image(data, mode)
        for observer in rig.OBSERVERS:
            ref = evaluator(data, key_of(data, name), observer)
            offer = a1_emit.prepare(data, observer)[1]
            subject = json.loads(offer)["subject"]
            got = child(images[mode], offer)
            hand = child(images[mode], by_hand(docs.RIGHT[name], subject, observer))
            if not (ref[0] == 0 and (ref[1] in ("public-projection", "check-reader")) == (name not in docs.REPORTS) and got[:3] == ref[:3] and hand[:3] == ref[:3] and got[4] and (gate(name, offer, data) or "judge: Unsupported").startswith("judge: Unsupported")):
                raise SystemExit(f"the right start {name} doesn't run alike: {ref} {got} {hand} {gate(name, offer, data)}")
    return images, subject


IMAGES = {}


def look(job):
    name, rule, what, doc = job
    if name not in IMAGES:
        IMAGES[name] = right(name)
    images, subject = IMAGES[name]
    data = docs.raw(doc)
    key = key_of(data, name)
    ref = {o: evaluator(data, key, o) for o in rig.OBSERVERS}
    row = dict(start=name, rule=rule, what=what, sha=sha(data), ref=ref, write=says(lambda: a1_emit.prepare(data, "ordinary")), emit=says(lambda: a1_bundle.bundle(data, "production", None, 0)), whole=None)
    if not row["write"] and not row["emit"]:
        row["whole"] = {}
        for mode in rig.MODES:
            image = rig.image(data, mode)
            for o in rig.OBSERVERS:
                row["whole"][mode + " " + o] = child(image, a1_emit.prepare(data, o)[1])
    offer = by_hand(doc, subject, "ordinary")
    seen = offer != by_hand(docs.RIGHT[name], subject, "ordinary")
    row["hand"] = {o: child(images["production"], by_hand(doc, subject, o)) for o in rig.OBSERVERS} if offer is not None and seen else None
    row["gate"] = gate(name, offer if seen else None, data)
    return row


def verdict(row):
    """One word for the whole way, over both observers and modes."""
    refuses = [r[0] == 2 for r in row["ref"].values()]
    if row["write"] or row["emit"]:
        said = (row["write"] or row["emit"])
        if all(refuses):
            return "both refuse" if said.startswith("refuses") else "both refuse, the writer by a Python error"
        return "only compiled refuses" if not any(refuses) else "only compiled refuses, one observer"
    words = set()
    for mode_observer, got in row["whole"].items():
        ref = row["ref"][mode_observer.split(" ")[1]]
        if ref[0] == 2:
            words.add("both refuse" if got[1] == "refuses" else "ONLY THE EVALUATOR REFUSES")
        elif got[1] == "refuses":
            words.add("only compiled refuses")
        elif got[:3] == ref[:3] and got[4]:
            words.add("both answer alike")
        else:
            words.add("OTHER RECORD" if got[0] == 0 else "only compiled stops")
    if words == {"both refuse", "both answer alike"}:
        return "both alike, by observer"
    return " + ".join(sorted(words))


def main():
    begun = time.time()
    names = sys.argv[2:] or list(docs.RIGHT)
    jobs = [(n, *w) for n in names for w in docs.wrong(n)]
    for n in names:
        right(n)
    with rig.pool() as pool, open(sys.argv[1], "w") as out:
        for row in pool.map(look, jobs, chunksize=8):
            row["verdict"] = verdict(row)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(jobs), "documents,", round(time.time() - begun), "s")


if __name__ == "__main__":
    main()
