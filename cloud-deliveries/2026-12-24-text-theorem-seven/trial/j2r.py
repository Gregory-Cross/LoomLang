import j2,lab; from joint import go
C=list(j2.cases()); deep=lambda n: any(n.endswith(s) or s+" " in n for s in ["%d deep"%k for k in range(13,99)]) or ("2^" in n and int("".join(ch for ch in n.split("2^")[1].split()[0] if ch.isdigit()))>12)
go([c for c in C if not deep(c[0])])
print("image only:")
for n,d,q in C:
    if deep(n):
        z=lab.run(lab.image(d,q,harness=False),d); print("  ",n,"| exit",z.exit,z.last.get("kind"),z.err[-1:])
