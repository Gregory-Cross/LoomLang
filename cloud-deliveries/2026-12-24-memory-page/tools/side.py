import alive, count
def of(m, e): return [[e["values"], e["calls"], e["growth"], e["check"]["affordable"]] for e in m if e["check"]]
def a(doc):
    r = alive.Run(doc).run(); return dict(checks=of(r.events, 0), events=[[e["site"], e["visit"], e["paid"]] for e in r.events], paid=list(r.paid), largest_alive=r.largest, end=r.end)
def c(doc):
    r = count.Count(doc).run(); return dict(checks=of(r.events, 0), events=[[e["site"], e["visit"], e["paid"]] for e in r.events], paid=list(r.paid), largest_alive=r.peak, end=r.end)
def zero_division(doc):
    class R(alive.Run):
        met = False
        def operate(self, d, site, kind, node, got):
            if node[:2] == ["prim", "divmod"] and got[0].kind == got[1].kind == "nat" and got[1].n == 0: self.met = True
            return super().operate(d, site, kind, node, got)
    return R(doc).run().met
def shared(end):
    uses = [p for e in end["blocks"] for p in (e[1] if e[0] == "tuple" else e[4:])]
    return any(end["blocks"][p][0] != "natural" and uses.count(p) > 1 for p in uses)
