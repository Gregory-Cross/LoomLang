"""The record as L-d and L-e describe it, on whole raw records: place and members of each LiveCheck, the refusal, the interruption, the
line `unreached`, names, no `interned`, the projection, the grant shown. The two observers must show the same checks.
form.py IMAGE FROM TO [plant]   With `plant` each rule is broken once in a record that kept it, and must be noticed."""
import copy, json, random, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from drawn import Draw, grants
from run import raw
FORMS = {"add", "sub", "compare", "length", "tuple", "case"}
MEMBERS = {"affordable", "deficit", "growth", "limit", "phase", "rooms", "values"}


def breaches(doc, lines):
    bad, k, top = [], 0, 0; say = lambda ok, what: ok or bad.append(what)
    grant = doc["grant"]; defs = doc["program"]["definitions"]
    for n, e in enumerate(lines):
        if "start_context" in e: say(e["start_context"]["grant"] == grant, "grant")
        if e["kind"] != "private-event": continue
        ph = [f["phase"] for f in e["fragments"]]; t = e["terminal"]; stop = t.get("stop", {}); sized = "WorkHold" in ph
        say('"interned"' not in json.dumps(e), "interned"); say(ph.count("LiveCheck") <= 1, "one check")
        whole = None
        if e["event"] == "call":
            d, site = e["site"].split("."); s = defs[d]["sites"]; tail = [defs[d]["root"]] if "root" in defs[d] else [r["body"] for r in defs[d]["rules"]]
            for x in tail:
                f = s[x]
                if f[0] == "let": tail.append(f[2])
                if f[0] == "case_of": tail += [b for _, b in f[3]] + ([f[4]] if f[4] else [])
            whole = site in tail and s[site][1] == d
        grows = e["event"] in ("entry", "call") and not whole or e["event"] in FORMS and (e["requested"] or [0, 0])[1] not in (0, None)
        reached = "FullHold" in ph or stop.get("axis") == "live"
        if reached: say(("LiveCheck" in ph) == bool(grows), "which events are checked")
        if "LiveCheck" in ph:
            i = ph.index("LiveCheck"); f = e["fragments"][i]; a = f["values"] + f["rooms"] + f["growth"]
            say(set(f) == MEMBERS and f["limit"] == grant["L"] and f["deficit"] == max(0, a - grant["L"]) and f["affordable"] == (a <= grant["L"]), "members")
            say(ph[i-1] == ("SizePass" if sized else "WorkCheck" if e["event"] in ("entry", "call") else "PairCheck"), "before the check")
            say(ph[i+1:i+2] == (["FullHold"] if f["affordable"] else ["Release"] if sized else []), "after the check")
            if "commit" in t: top = max(top, a)
        if "commit" in t and e["event"] in FORMS and e["event_debit"][1]:
            k += 1; say([f["reference"] for f in e["fragments"] if f["phase"] == "Stage"][-1] == ["formed", k], "k-th name")
        if stop.get("axis") == "live":
            held = [[e["requested"][0], 0]] if sized else []
            say(e["phase"] == stop["phase"] == "LiveCheck" and e["deficits"] == [0, 0] and e["event_debit"] == [0, 0] and e["holds_reached"] == held == e["holds_released"], "refusal")
            if e["event"] == "call" and "rules" in defs[e["source"]["target"]]:
                x = lines[n+1]; say((x.get("selection"), x.get("phase")) == ("unreached", "LiveCheck"), "unreached")
            say(lines[-1]["projection"].get("stop") == {"axis": "live"}, "projection")
    say(lines[-1]["kind"] == "pre-entry" or lines[-1].get("largest_alive") == top, "largest_alive")
    return bad


def one(args):
    image, seed = args; r = random.Random(seed); d = Draw(seed); out = Counter(); bad = []; kept = []
    base = d.document({"W": 250, "C": 900, "L": 10**6}); c, o, _ = raw(image, base); ls = [json.loads(l) for l in o.splitlines()]
    ev = [e for e in ls if e["kind"] == "private-event" and "commit" in e["terminal"]]
    w, cc = (sum(e["event_debit"][i] for e in ev) for i in (0, 1)); plans = [(g, None) for g in grants(r, w, cc, ls[-1]["largest_alive"])]
    x = r.choice(ev); plans.append(({"W": w, "C": cc, "L": 10**6}, {"selection": [*x["site"].split("."), x["visit"]], "after": "hold", "cause": "c"}))
    for g, p in plans:
        doc = d.document(g, p); two = []
        for observer in ("ordinary", "linked-exact"):
            c, o, _ = raw(image, doc, observer); lines = [json.loads(l) for l in o.splitlines()]; out["records"] += 1
            b = breaches(doc, lines); bad += [(seed, x) for x in b]; two.append([[f for f in e["fragments"] if f["phase"] == "LiveCheck"] for e in lines if e["kind"] == "private-event"] + [lines[-1].get("largest_alive")])
        out["LiveChecks"] += sum(map(len, two[0][:-1])); two[0] == two[1] or bad.append((seed, "observers")); kept.append((doc, lines))
    return out, bad, kept


def plants(doc, lines):
    def ed(what, find, change):
        x = copy.deepcopy(lines)
        for e in x:
            if find(e): change(e); return what, bool(breaches(doc, x))
    pe = lambda e: e["kind"] == "private-event"; chk = lambda e: pe(e) and any(f["phase"] == "LiveCheck" for f in e["fragments"]); live = lambda e: pe(e) and e["terminal"].get("stop", {}).get("axis") == "live"
    lc = lambda e: next(f for f in e["fragments"] if f["phase"] == "LiveCheck")
    yield ed("deficit", chk, lambda e: lc(e).update(deficit=lc(e)["deficit"] + 1)); yield ed("limit", chk, lambda e: lc(e).update(limit=0 if lc(e)["limit"] else 1))
    yield ed("check left out", chk, lambda e: e["fragments"].remove(lc(e))); yield ed("check moved", chk, lambda e: e["fragments"].insert(0, e["fragments"].pop(e["fragments"].index(lc(e)))))
    yield ed("deficits of a refusal", live, lambda e: e.update(deficits=[0, 1])); yield ed("phase of a refusal", live, lambda e: e.update(phase="PairCheck"))
    yield ed("holds", live, lambda e: e.update(holds_released=[[9, 9]])); yield ed("unreached line", lambda e: e.get("selection") == "unreached" and e.get("phase") == "LiveCheck", lambda e: e.update(phase="WorkCheck"))
    yield ed("name", lambda e: pe(e) and e["event"] in FORMS and "commit" in e["terminal"] and e["event_debit"][1], lambda e: [f.update(reference=["formed", 99999]) for f in e["fragments"] if f["phase"] == "Stage"])
    yield ed("largest", lambda e: "largest_alive" in e, lambda e: e.update(largest_alive=e["largest_alive"] + 1))
    yield ed("grant", lambda e: "start_context" in e, lambda e: e["start_context"]["grant"].update(L=10**9 + 1)); yield ed("projection", lambda e: e.get("projection", {}).get("stop") == {"axis": "live"}, lambda e: e["projection"].update(stop={"axis": "work"}))
    yield ed("interned", lambda e: pe(e), lambda e: e.update(interned=False))


if __name__ == "__main__":
    total, bad, seen, missed = Counter(), [], Counter(), Counter()
    with ThreadPoolExecutor(4) as pool:
        for c, b, kept in pool.map(one, [(sys.argv[1], s) for s in range(int(sys.argv[2]), int(sys.argv[3]))]):
            total += c; bad += b
            if sys.argv[4:] == ["plant"]:
                for doc, lines in kept:
                    for p in plants(doc, lines):
                        if p: seen[p[0]] += p[1]; missed[p[0]] += not p[1]
    print(dict(total), "breaches:", len(bad), bad[:6])
    if seen: print("planted and noticed:", dict(seen), "not noticed:", {k: v for k, v in missed.items() if v})
    sys.exit(bool(bad))
