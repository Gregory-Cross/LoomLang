"""SR1 written from DEFINITION.md's text alone (reviewer's codec; imports nothing of the author's)."""
import base64, json, re
B = lambda b: base64.b64encode(b).decode()
J = lambda x: json.dumps(x, separators=(',', ':')).encode() + b'\n'
MIN, DIST, LEN = 8, 65536, 65535

def scan(start, skip_any=True):
    """String tokens: a quote to the next unescaped quote; skip_any: a backslash escapes ANY byte, LF included."""
    out, p, n = [], 0, len(start)
    while p < n:
        if start[p] != 34: p += 1; continue
        q = p + 1; ok = False
        while q < n:
            if start[q] == 92:
                if not skip_any and start[q+1:q+2] == b'\n': break
                q += 2; continue
            if start[q] == 34: ok = True; break
            q += 1
        if ok: out.append(start[p:q+1]); p = q + 1
        else: p += 1
    return out

def head(start):
    return ['SR1', None if start is None else B(start),
            sorted({B(t) for t in scan(start or b'') if len(t) >= 4})]

def enc(raw, h, MIN=MIN, DIST=DIST, LEN=LEN, tiehead=True):
    names = [base64.b64decode(x) for x in h[2]]
    by = {}
    for i, s in enumerate(names): by.setdefault(s[:4], []).append((-len(s), i, s))
    for v in by.values(): v.sort()
    seen, p, toks, lit = {}, 0, [], bytearray()
    while p < len(raw):
        k = raw[p:p+4]
        hi = next(((i, len(s)) for _, i, s in by.get(k, ()) if raw[p:p+len(s)] == s), None)
        q = seen.get(k) if len(k) == 4 else None; m = 0
        if q is not None and p - q <= DIST:
            lo = 4; m = 4
            while m < LEN and p + m < len(raw) and raw[q+m] == raw[p+m]: m += 1
        hl = hi[1] if hi else 0
        n = max(hl, m)
        if n >= MIN:
            if lit: toks.append(B(lit)); lit = bytearray()
            toks.append(['h', hi[0]] if hl and (hl > m or hl == m and tiehead) else ['b', p - q, m])
        else: lit.append(raw[p]); n = 1
        for t in range(p, p + n):
            if t + 4 <= len(raw): seen[raw[t:t+4]] = t
        p += n
    if lit: toks.append(B(lit))
    c, r = J(['c', toks]), J(['r', B(raw)])
    return c if len(c) < len(r) else r

def dec(rec, h):
    k, v = json.loads(rec)
    if k == 'r': return base64.b64decode(v)
    o = bytearray()
    for t in v:
        if isinstance(t, str): o += base64.b64decode(t)
        elif t[0] == 'h': o += base64.b64decode(h[2][t[1]])
        else:
            for _ in range(t[2]): o.append(o[-t[1]])
    return bytes(o)
