"""Post-freeze one-seam variants. No implementation under attack.

Only abstract noncryptographic routing and exact keyed semantics are tested.
Wrong semantic keys model a faulty key encoder; they intentionally compare
the wrong field subsets independent of their bucket placement.
"""
from dataclasses import dataclass
from store_model import N,T,C,EMPTY,NONE,LinearIndex,Machine,Entry,TOMB,EMPTY_CELL,BadStore,Capped,h

@dataclass(frozen=True)
class Fault:
    id: str
    op: str
    family: str
    title: str
    strength: str

def F(i,op,fam,title,strength="routing-independent"):
    return Fault(f"F{i:02}",op,fam,title,strength)

FAULTS = (
    F(1,"search","repeat","end lookup at the first occupied nonmatching cell","routing-dependent"),
    F(2,"compare","repeat","mistake abstract route number equality for content equality","routing-dependent"),
    F(3,"search","tail-cell","skip the last array cell during lookup","routing-dependent"),
    F(4,"search","repeat","return a hit without transferring one owned use"),
    F(5,"search","repeat","record an existing key as a miss without changing its identity"),
    F(6,"compare","digits","replace a natural's digits by its bit width"),
    F(7,"compare","digits","omit the least-significant natural digit"),
    F(8,"compare","repeat","strip sort discriminator, collapsing a natural with a one-field tuple"),
    F(9,"compare","order","sort tuple fields in the key rather than keep their order"),
    F(10,"compare","last","retain arity but omit the final tuple slot from equality"),
    F(11,"compare","arity","erase the last zero field and key arity accordingly"),
    F(12,"compare","multiple","replace repeated tuple positions by their first occurrence"),
    F(13,"compare","tag","omit resolved choice identity from the case key"),
    F(14,"compare","ordinal","omit choice alternative ordinal from the case key"),
    F(15,"compare","payload","omit payload from case equality"),
    F(16,"compare","none-neighbor","conflate option.0(nonempty) with built-in none"),
    F(17,"insert","repeat","allocate a new canonical name on a hit"),
    F(18,"insert","hit-next","increment formed ordinal after a hit"),
    F(19,"insert","repeat","publish a miss but omit the durable index insertion"),
    F(20,"insert","repeat","number formed identities from zero"),
    F(21,"insert","tail-cell","use seeded natural zero's pooled spelling rather than canonical spelling"),
    F(22,"insert","escape","publish prospective formed name on a Hold-stage cut"),
    F(23,"insert","stage","skip preparing a physical candidate backing on a formation hit"),
    F(24,"insert","stage","skip the paid debit on a formation hit"),
    F(25,"grow","growth","move to new array without migrating any previous key"),
    F(26,"grow","move","leave migrated entries at old positions after the capacity change","routing-dependent"),
    F(27,"grow","overflow","never expand the runtime table"),
    F(28,"remove","tombstone","stop at a deletion marker before a still-live key","routing-dependent; eviction seam"),
    F(29,"remove","dead","treat reclaimed backing as live on durable-key hit","conditional backing model"),
    F(30,"remove","dead","remove durable identity on last backing release","conditional lifetime"),
    F(31,"remove","edges","acquire only one owned slot for two repeated children"),
    F(32,"remove","leak","leave all owner counts unchanged on scope exit"),
)

def wrong_key(k, f):
    sort = k[0]
    if sort == "N":
        if f == "F06":
            return sort,h(k)
        if f == "F07":
            return sort,k[1]//2
        if f == "F08":
            return ("scalar",k[1])
        return k
    if sort == "T":
        xs = k[1]
        if f == "F08" and len(xs) == 1 and xs[0][0] == "N":
            return ("scalar",xs[0][1])
        if f == "F09":
            return sort,tuple(sorted(xs,key=repr))
        if f == "F10":
            return sort,len(xs),xs[:-1]
        if f == "F11":
            ys=xs
            while ys and ys[-1] == N(0):
                ys=ys[:-1]
            return sort,ys
        if f == "F12":
            return sort,tuple(dict.fromkeys(xs))
        return k
    if f == "F13":
        return sort,k[2],k[3]
    if f == "F14":
        return sort,k[1],k[3]
    if f == "F15":
        return sort,k[1],k[2]
    if f == "F16" and k[1:3] == ("option",0):
        return NONE
    return k

class FaultIndex(LinearIndex):
    def __init__(self,*args, fault="ok"):
        super().__init__(*args)
        self.fault = fault
        self.armed = False
        self.in_order = []

    def add(self, x, in_grow=False):
        if self.armed and self.fault=="F27":
            return super().add(x, in_grow=True)
        return super().add(x, in_grow=in_grow)

    def remember(self,e):
        self.in_order.append(e)

    def lookup(self, k):
        f=self.fault
        if not self.armed:
            return super().lookup(k)
        if f in {"F06","F07","F08","F09","F10","F11","F12","F13","F14","F15","F16"}:
            # Model corruption at the logical encoder seam, equivalent to
            # lookup by only that key. Bind earliest matching inserted entry
            # to make this semantics independent of physical routing.
            w=wrong_key(k,f)
            self.probes += 1
            return next((e for e in self.in_order if wrong_key(e.value,f)==w),None)
        if f not in {"F01","F02","F03","F28"}:
            return super().lookup(k)
        p=self.home(k)
        for n in range(self.capacity):
            q=(p+n)%self.capacity
            if f=="F03" and q==self.capacity-1:
                return None
            e=self.cells[q]
            self.probes+=1
            if e is EMPTY_CELL or e is TOMB and f=="F28":
                return None
            if isinstance(e, Entry):
                matches=(self.home(e.value)==p) if f=="F02" else e.value==k
                if matches:return e
                if f=="F01":return None
        return None

    def grow(self):
        if not self.armed or self.fault not in ("F25","F26"):
            return super().grow()
        prev=self.cells
        self.capacity*=2
        if self.capacity>4096:
            raise Capped("toy table cells")
        self.grows+=1
        if self.fault=="F25":
            self.cells=[EMPTY_CELL]*self.capacity
            self.count=0
        else:
            self.cells=prev+[EMPTY_CELL]*len(prev)


class Mutant(Machine):
    def __init__(self,settings,*,lifetime,fault):
        self.fault=fault
        super().__init__(settings,lifetime=lifetime,index=lambda *args: FaultIndex(*args,fault=fault))

    def hooks(self, kind, *parts):
        f=self.fault
        if kind=="arm":
            self.i.armed=True
            if f=="F21" and ("canonical","natural-zero") not in self.names:
                raise BadStore("bad control: lacks seeded zero")
        return {
            ("skip-owner","F04"): lambda:bool(parts and parts[0]),
            ("false-hit-mark","F05"): lambda:bool(parts and parts[0]),
            ("duplicate-hit","F17"): lambda:bool(parts and parts[0]),
            ("advance-on-hit","F18"): lambda:bool(parts and parts[0]),
            ("skip-insert","F19"): lambda:True,
            ("miss-name","F20"): lambda:("formed",parts[0]),
            ("publish-before-commit","F22"): lambda:True,
            ("skip-hit-stage","F23"): lambda:bool(parts and parts[0]),
            ("skip-hit-debit","F24"): lambda:bool(parts and parts[0]),
            ("stale-backing","F29"): lambda:True,
            ("forget-key","F30"): lambda:True,
            ("dedup-retains","F31"): lambda:True,
            ("skip-drop","F32"): lambda:True,
        }.get((kind,f),lambda:None)()

    def seed(self,label,value):
        super().seed(label,value)
        self.i.remember(Entry(self.vars[label],value))

    def seed_all(self,seeds):
        super().seed_all(seeds)
        for label,v in (("@empty-tuple",EMPTY),("@none",NONE)):
            name=self.vars[label]
            if not any(e.name==name for e in self.i.in_order):
                self.i.remember(Entry(name,v))

    def install(self,v,names,known_hit=False):
        e=super().install(v,names,known_hit)
        self.i.remember(e)
        return e

    def make(self,v,out,op,req,inputs,paid=True,terminal="commit"):
        super().make(v,out,op,req,inputs,paid,terminal)
        if paid and self.fault=="F21" and v==N(0):
            # A naming evidence-plane error, not a change of object. The
            # seed was correctly allocated; runtime receipt uses wrong label.
            self.records[-1]["name"]=["pool","z"]
