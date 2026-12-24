# PROPOSED minimal changes, not applied
Exact scope tool/run_sheet.py SHA256 0dbf705f3c5b1581bea11d0732a1445a2989b3ffafcff656f8c04295ca4059d0.
1. In verdict(), inside try directly before loop at line62, add `need(lines.endswith(b"\n"), "missing final LF")`.
2. Immediately after line67 final-kind check, add:

```python
if last == "public-projection":
    projection = x.get("projection")
    need(type(projection) is dict and len(set(projection) & {"result", "stop", "failure"}) == 1, "missing or conflicting terminal outcome")
if last == "pre-entry":
    need(type(x.get("report")) is dict, "missing pre-entry report")
```
Shape only, not semantic validation. Preserve check-reader exception and rerun prior profiles/E4 draft; 1256 healthy outputs satisfy the weaker at-least-one test (except reader/pre-entry).
3. In check() line92 add `taken` to compared members, or derive replay verdict from its own files. For dishonest producers FD offset is not bytes consumed (seek counterexample); narrow page to position reached end or explicit trusted producer contract. Pipe disallows seek but writing to pipe still doesn't prove application inspected bytes.
4. Lines78–79 replace overwrite by create-exclusive (`open("xb")`), check all writes. Prefer private temp directory plus atomic no-replace publish, or verify opened directory identity when writing; no follow inserted symlink. Windows needs independent portable implementation/test. Explicitly require exclusive destination control until robust publication; never delete an existing folder blindly.
5. Narrow binary identity to before/after file fingerprint unless execution is bound to opened file; not libraries or helpers.
6. Report polling limits accurately; cap streaming reads and overshoot, not unbounded read of temp output. Hard system file quota separate. Test exact 64MB boundary and time race.
