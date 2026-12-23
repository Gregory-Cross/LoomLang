"""Two more looks at edition 1, beside the 1,000 documents.
  python3 extra.py edges            documents that the evaluator runs and that look odd: does the compiler take them?
  python3 extra.py bytes N OUT      N documents with one byte changed, dropped or put in (seeded), anywhere in the document"""
import collections, json, random, sys
import campaign1 as C, documents as D, rig
O = D.O


def edges():
    def variant(name, k, change):
        d = D.healthy(k); t = D.tree(d); change(t, d); data = D.ser(t) + b"\n"
        refs = {o: C.evaluator(data, C.key_of(t, d), o) for o in rig.OBSERVERS}
        made, no = C.attempt(rig.image, data, "production")
        offers, nope = C.attempt(lambda: {o: rig.a1_emit.prepare(data, o)[1] for o in rig.OBSERVERS})
        says = {o: rig.judge(refs[o], rig.run(made, offers[o])) or "same bytes" if refs[o][0] == 0 else "both refuse" if rig.judge(refs[o], rig.run(made, offers[o])) is None else "only the evaluator refuses" for o in refs} if made and offers else no or nope
        print(name, "| healthy", k, "| evaluator", [refs[o][0] if refs[o][0] == 0 else refs[o][2][:90].decode() for o in refs], "| compiled", says)
    put = D.put
    def site_name(new):
        def f(t, d):
            n = "main"; old = d["program"]["definitions"][n]["root"]; h, i = D.spot(t, D.site_path(n, old)); h[i][0] = new; put(t, D.P(n, "root"), new)
            for k, x in D.at(t, D.P(n, "sites")):
                if x[0] == "local" and x[1] == n + "." + old: x[1] = n + "." + new
        return f
    k = 1
    for new in ("é", "a b", "0", "s-1", "s'1", 'x/y', "~"):
        variant("site named " + repr(new), k, site_name(new))
        variant("parameter named " + repr(new), k, lambda t, d: D.rename(t, d, "main", new))
        def label(t, d):
            for key, v in t:
                if key == "pool":
                    for m in v:
                        if m[0] == "v0": m[0] = new
                if key == "admissions":
                    for m in v:
                        if m[1] == "v0": m[1] = new
            for n, o in D.sites(d, "literal"):
                x = D.at(t, D.site_path(n, o))
                if x[1] == "v0": x[1] = new
        variant("pool label " + repr(new), k, label)
    variant("handle named 'é b'", k, lambda t, d: (put(t, ("admissions",), O([["é b", "v0"]])), put(t, ("offered",), ["é b"])))
    variant("definition named entry", 1, lambda t, d: (put(t, ("program", "entry"), "entry"), put(t, ("program", "definitions"), O([["entry", D.tree({"parameters": ["p"], "root": "a", "sites": {"a": ["local", "entry.p"]}})]])),
                                                       put(t, ("selection",), ["entry", "entry", 1]), put(t, ("context", "schedule"), "no-external-interruption")))
    for m, v in (("canonical", "K1"), ("hash", ""), ("hash", "sha256:00")):
        variant("descriptors.%s = %r" % (m, v), k, lambda t, d: put(t, ("context", "descriptors", m), v))
    variant("declarations []", k, lambda t, d: put(t, ("declarations",), []))
    variant("declarations {c:2}", k, lambda t, d: put(t, ("declarations",), O([["c", 2]])))
    variant("declarations [[c,2]]", k, lambda t, d: put(t, ("declarations",), [["c", 2]]))
    variant("labels of other alphabets", k, lambda t, d: put(t, ("context", "build"), "\u00e9\U0001F600\u2028\x7f\u00a0"))
    variant("start MIX3 with another edition in its key", 5, lambda t, d: (put(t, ("start",), "MIX3"), put(t, ("fixture_key",), "B13/MIX3@x")))
    variant("another edition in the key", 5, lambda t, d: put(t, ("fixture_key",), "B13/%s@x" % d["start"]))
    variant("a second handle in the map for one entry", k, lambda t, d: D.at(t, ("admissions",)).append(["zz", "v0"]))
    variant("a label of 100000 letters", k, lambda t, d: put(t, ("context", "build"), "x" * 100000))
    variant("a number of 5000 digits", k, lambda t, d: put(t, ("pool", "v0"), D.Raw(b"7" * 5000)))
    variant("spaces, tabs, CR and LF between the parts", k, lambda t, d: put(t, ("grant",), D.Raw(b' {\t"W" : 5 ,\r\n "C": 5 } ')))
    variant("members in another order", k, lambda t, d: t.reverse())


def changed(i):
    r = random.Random("bytes %d" % i); k = r.randrange(100); d = D.healthy(k); b = D.ser(D.tree(d))
    j = r.randrange(len(b)); new = bytes([r.choice(b'"\\{}[],:0123456789-.eE nulx\x00\x1f\x7f\x80\xc3')]) if r.random() < .8 else bytes([b[j] ^ 1 << r.randrange(8)])
    how = r.randrange(3); data = (b[:j] + new + b[j + 1:] if how == 0 else b[:j] + b[j + 1:] if how == 1 else b[:j] + new + b[j:]) + b"\n"
    if data == b + b"\n": return None
    try: t = D.tree(json.loads(data)); key = C.key_of(t, d) if isinstance(t, O) else "x"
    except (ValueError, RecursionError): t = None; key = C.key_of(D.tree(d), d)
    if "\x00" in key or any("\ud800" <= c < "\ue000" for c in key): key = "x"
    refs = {o: C.evaluator(data, key, o) for o in rig.OBSERVERS}
    made, no = C.attempt(rig.image, data, "production")
    offers, nope = C.attempt(lambda: {o: rig.a1_emit.prepare(data, o)[1] for o in rig.OBSERVERS})
    faults = []
    for o in rig.OBSERVERS:
        if made and offers: f = rig.judge(refs[o], rig.run(made, offers[o]))
        else: f = None if refs[o][0] == 2 else "over-refusal: " + (no or nope)
        if f: faults.append([o, f])
    at = b.find(b',"program":{"entry"')
    if j < at:  # past prepare(): the same bytes without the program, to the healthy image
        cut = data[:-1]; end = cut.rfind(b',"program":{"entry"')
        for o in rig.OBSERVERS:
            more = D.ser(O([["format", "M2-offer-1"], ["observer", o], ["subject", rig.a1_emit.digest(rig.a1_emit.encode(d["program"]))]]))
            offer = cut[:end] + b"," + more[1:] + b"\n"
            f = rig.judge(refs[o], rig.run(rig.image(rig.raw(d), "production"), offer))
            if f and b"-pair" in cut and '"profile":"%s"' % d["context"]["descriptors"]["profile"] in data.decode(errors="replace"): faults.append([o + ", image alone", f])
    return dict(i=i, codes=[refs[o][0] for o in refs], why=refs["ordinary"][2].decode(errors="replace")[:120], faults=faults, data=data.decode("latin1") if faults else None)


if __name__ == "__main__":
    if sys.argv[1] == "edges":
        edges(); sys.exit()
    n = int(sys.argv[2])
    with rig.pool(2) as p:
        rows = [x for x in p.map(changed, range(n), chunksize=8) if x]
    open(sys.argv[3], "w").write("".join(json.dumps(x) + "\n" for x in rows))
    print(len(rows), "documents,", sum(2 in x["codes"] for x in rows), "refused by the evaluator,", sum(bool(x["faults"]) for x in rows), "with a difference")
    kinds = collections.Counter((x["why"].split(" at ")[0][:70], f[0], f[1][:60]) for x in rows for f in x["faults"])
    for w, c in kinds.most_common(): print(c, w)
