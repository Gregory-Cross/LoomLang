"""Standalone desk verification of two exact Loom meter descriptors. No repo code is loaded."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import re

PIN = "0f6015e48b41d4b4fd397a8b2576f6c147934bb1"
B, D = 1 << 30, 10**9
WIDTH_LIMIT, DEC_LIMIT, PAIR_LIMIT = 262144, 80000, 6000000
KEYS = ('a','r','t','w')
COMMON = "overflow.actual-operands-32bit."
MOD = 1_000_000_007

def guard(test, msg):
    if not test:
        raise ValueError("CAPPED: " + msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def limbs(value):
    guard(0 <= value and value.bit_length() <= WIDTH_LIMIT, "binary width")
    row = []
    while value:
        row.append(value & (B-1))
        value >>= 30
    return row

def decode(row):
    value = 0
    for digit in reversed(row):
        assert 0 <= digit < B
        value = (value << 30) + digit
    guard(value.bit_length() <= WIDTH_LIMIT, "decoded width")
    return value

def power_by_squaring(e):
    assert type(e) is int and e >= 0
    guard(e < WIDTH_LIMIT, "fixture power exponent")
    steps = []
    def visit(n):
        if n == 0:
            return 1
        h = visit(n//2)
        squared = h*h
        z = squared if n % 2 == 0 else squared+squared
        assert z.bit_length() == n+1
        steps.append([n,n//2,n%2,z.bit_length()])
        return z
    return visit(e),steps

def column_product(x,y):
    guard(len(x)*len(y) <= PAIR_LIMIT, "digit pairs")
    coeff = [0]*(len(x)+len(y))
    visited = 0
    for i,a in enumerate(x):
        for j,b in enumerate(y):
            coeff[i+j] += a*b
            visited += 1
    carry = 0
    max_coeff=max(coeff)
    for i,t in enumerate(coeff):
        carry,coeff[i] = divmod(t+carry,B)
    assert carry == 0 and visited == len(x)*len(y)
    while coeff and not coeff[-1]:
        coeff.pop()
    return coeff,visited,max_coeff

def via_divisions(row):
    """Literal binary-limb long divisions by decimal powers, as a local model."""
    q=list(row)
    groups=[]
    visits=0
    while q:
        guard(len(groups)*9 < DEC_LIMIT, "decimal divisions")
        r=0
        for i in range(len(q)-1,-1,-1):
            q[i],r=divmod((r<<30)+q[i],D)
            visits+=1
        groups.append(r)
        while q and not q[-1]:
            q.pop()
    return groups or [0], visits

def via_horner(row):
    """Independent conversion: carry over decimal chunks per incoming binary limb."""
    z=[0]
    visits=0
    for limb in reversed(row):
        carry=limb
        for j,a in enumerate(z):
            carry,z[j]=divmod((a<<30)+carry,D)
            visits+=1
        while carry:
            guard(len(z)*9 < DEC_LIMIT, "decimal Horner chunks")
            carry,a=divmod(carry,D)
            z.append(a)
    return z,visits

def decimal_groups(groups):
    assert groups and all(0 <= g < D for g in groups)
    assert groups[-1] or len(groups)==1
    guard(1+(len(groups)-1)*9 <= DEC_LIMIT, "decimal render minimum")
    out=(str(groups[-1])+"".join(f'{g:09d}' for g in reversed(groups[:-1]))).encode("ascii")
    guard(len(out)<=DEC_LIMIT,"decimal render exact length")
    return out

def fp(data):
    r=0
    for b in data:
        r=(257*r+b+1)%MOD
    return r

def scan_decimal(data):
    # Independent aligned byte groups: never parse a whole giant decimal.
    h = len(data) % 9 or 9
    ns = [int(data[:h])]
    ns.extend(int(data[i:i+9]) for i in range(h,len(data),9))
    v = 0
    for n in ns:
        v=v*D+n
    return v

def canon(value,row,e):
    idx,shift=divmod(e,30)
    assert decode(row)==value==1<<e
    support=[[i,d] for i,d in enumerate(row) if d]
    assert len(row)==idx+1 and support==[[idx,1<<shift]]
    x,divs=via_divisions(row)
    y,horners=via_horner(row)
    d1,d2=decimal_groups(x),decimal_groups(y)
    assert x==y and d1==d2 and scan_decimal(d1)==value
    header=b'N'+d1+b'\n'
    assert re.fullmatch(rb'N(?:0|[1-9][0-9]*)\n',header)
    return {"exponent":e,"bit_width":value.bit_length(),"limb_count":len(row),
            "first_limbs":row[:2],"last_limbs":row[-2:],"nonzero_limbs":support,
            "limbs_le_u32_sha256":sha(b''.join(d.to_bytes(4,'little') for d in row)),
            "decimal_digits":len(d1),"decimal_groups":len(x),"decimal_sha256":sha(d1),
            "decimal_first_groups":[str(x[-1])]+[f'{g:09d}' for g in reversed(x[-3:-1])],
            "decimal_last_groups":[f'{g:09d}' for g in reversed(x[:3])],
            "decimal_division_limb_visits":divs,"decimal_horner_chunk_visits":horners,
            "header_bytes":len(header),"header_sha256":sha(header),"header_fingerprint":fp(header)}

def verify_inputs(root, manifest):
    binding = json.loads(manifest.read_bytes())
    assert binding["commit"]==PIN and len(binding["files"])==8
    for entry in binding["files"]:
        loc=root/entry["path"]; got=sha(loc.read_bytes())
        assert got==entry["sha256"],loc

def read_rows(pub):
    path = pub/"compiler/src/meter.ml"
    text=path.read_text()
    start="let provisional_prices = [\n"
    assert text.count(start)==1
    names=[]; rows={}
    for l in text.split(start,1)[1].split("\n]",1)[0].splitlines():
        m=re.fullmatch(r"\s*(\w+)_row,\s*\((\w+),\s*(\w+),\s*(\w+),\s*(\w+)\);",l)
        assert m is not None,l
        name=m[1].lower()
        assert name not in rows
        names.append(name); rows[name]=list(m.groups()[1:])
    assert names==["entry","literal","variable","call","return","add","sub","mul","wrong_kind","tuple"]
    independent_doc = [
        ("Zero","Zero","Zero","One"),("Zero","Zero","Zero","One"),
        ("Zero","Zero","Zero","One"),("Zero","Zero","Zero","One"),
        ("Zero","Zero","Zero","Zero"),("Sum_parts","Max_plus_one","Zero","Max_part"),
        ("Sum_parts","Left_part","Zero","Max_part"),("Sum_parts","Sum_parts","Zero","Product_parts"),
        ("Sum_parts","Zero","Zero","One"),("Field_sum","Width_plus_one","Zero","Zero")]
    assert [tuple(rows[n]) for n in names] == independent_doc
    return rows

def cases(pub):
    chosen={}
    for line_no,line in enumerate((pub/"compiler/fixtures/meter/cases.jsonl").read_text().splitlines(),1):
        raw=json.loads(line)
        if raw["id"] in (COMMON+"exact",COMMON+"one-less"):
            f=raw["funding"]
            assert f not in chosen and raw["id"]==COMMON+f
            assert raw == {"id":COMMON+f,"funding":f,"steps":[["mul","2^65536","2^65536"]]}
            chosen[f]={"line":line_no,**raw}
    assert sorted(chosen)==["exact","one-less"]
    return chosen

def quote_select(table,n1,n2):
    components={"Zero":0,"One":1,"Sum_parts":n1+n2,"Product_parts":n1*n2}
    return [components[c] for c in table["mul"]]

def inv(q):
    return [*q,sum(q)]

def budget(q,f):
    cut=sum(q)
    assert cut>0 and f in ("exact","one-less")
    return cut-(f=="one-less")

class ModeledStore:
    """The visible source shapes, not a claim about hash-table bucket internals."""
    def __init__(self, values):
        self.v=values
        self.cells={fp(b'O\n'):[(0, None, ())]}
        self.n=1
    def natural(self,z):
        key,ds,hs=self.v[z]
        nodes=self.cells.setdefault(hs,[])
        fresh=self.n
        for old,key2,ds2 in nodes:
            if ds==ds2:
                assert key==key2
                return [fresh,old,False]
        nodes.append((fresh,key,ds))
        self.n+=1
        return [fresh,fresh,True]

def transaction(q,b,x,y,values,doc,mut=None):
    store=ModeledStore(values)
    args=[store.natural(x),store.natural(y)] if mut!="duplicate_argument_node" else [[1,1,True],[2,2,True]]
    if mut=="duplicate_argument_node":
        store.n+=2
    before=store.n
    cost=sum(q)
    if b>=cost or mut=="build_on_shortfall":
        guard(x.bit_length()+y.bit_length()<=WIDTH_LIMIT,"callback product bound")
        product=(x*y)&0xffffffff if mut=="truncate_32bit" else x*y
        if product==0 and mut=="truncate_32bit":
            link=store.natural(0)
            result=["ZERO",0,sha(b'N0\n'),link]
        elif mut=="quote_without_product":
            result=None
        else:
            link=store.natural(product)
            s=doc["product"]; h=s["header_sha256"]
            if mut=="drop_decimal_group":
                h=s["dropped_group_header_control_sha256"]
            result=["PRODUCT",s["bit_width"],h,link]
        if b<cost:  # Deliberately bad rule: invoke a callback on a retained stop.
            state="fuel.insufficient"; callback=1; used=0; remain=b; during=[0,b]; failed=0
        else:
            state="paid"; callback=1; used=cost; remain=b-cost; during=[used,remain]; failed=None
    else:
        result=None; state="fuel.insufficient"; callback=0; used=0; remain=b; during=None; failed=0
    return {"quote":inv(q),"effective_invoice":inv(q),"budget":b,"status":state,
            "effective_step":0,"callbacks":callback,"failed_debit":failed,"used":used,
            "remaining":remain,"during":during,"argument_lookups":args,"nodes_before":before,
            "nodes_after":store.n,"insertion_delta":store.n-before,"result":result}

def expected(q,b,doc):
    """Independent closed-form, not a store simulator."""
    total=q[0]+q[1]+q[2]+q[3]
    paid=total<=b
    debit=total if paid else 0
    frame=None
    if paid:
        p=doc["product"]
        frame=["PRODUCT",p["exponent"]+1,p["header_sha256"],[2,2,True]]
    return {"quote":[*q,total],"effective_invoice":[*q,total],"budget":b,
            "status":("paid" if paid else "fuel.insufficient"),"effective_step":0,
            "callbacks":int(paid),"failed_debit":None if paid else 0,"used":debit,
            "remaining":b-debit,"during":[debit,b-debit] if paid else None,
            "argument_lookups":[[1,1,True],[2,1,False]],"nodes_before":2,
            "nodes_after":2+int(paid),"insertion_delta":int(paid),"result":frame}

def probe_projection(t):
    def invoice(x):
        return "mul("+",".join(map(str,x))+")"
    def bal(x):
        return ','.join(map(str,x))
    return "budget="+str(t["budget"])+";"+"|".join((
      invoice(t["quote"]),t["status"],invoice(t["effective_invoice"]),str(t["effective_step"]),
      '-' if t["failed_debit"] is None else str(t["failed_debit"]),bal((t["used"],t["remaining"])),
      str(t["callbacks"]),'-' if t["during"] is None else bal(t["during"]),str(t["insertion_delta"])))

def evidence(pub):
    selected=cases(pub)
    pricing=read_rows(pub)
    x, ladder = power_by_squaring(65536)
    y, second = power_by_squaring(65536)
    assert x==y and ladder==second and x==(1<<65536)
    xx=limbs(x); yy=limbs(y)
    guard(x.bit_length()+y.bit_length()<=WIDTH_LIMIT,"direct product bound")
    xy=x*y
    guard(xy.bit_length()<=WIDTH_LIMIT,"direct product width")
    zz, visited,max_coeff=column_product(xx,yy)
    assert decode(zz)==xy and zz==limbs(xy)
    arg, prod = canon(x,xx,65536), canon(xy,zz,131072)
    g,_=via_divisions(zz)
    prod["dropped_group_header_control_sha256"]=sha(b'N'+decimal_groups(g[:1]+g[2:])+b'\n')
    o={"schema":"loom-desk-actual-meter-materialization/1","commit":PIN,"cases":selected,
       "caps":{"integer_bits":WIDTH_LIMIT,"decimal_digits":DEC_LIMIT,"product_limb_pairs":PAIR_LIMIT},
       "operand":arg,"product":prod,"limb_pairs":visited,"column_max_raw_coefficient":max_coeff,"square_and_double":ladder,
       "reference_rows":pricing,"cells":[],"controls":[],"mutants":[]}
    vals={x:("ARG",tuple(xx),arg["header_fingerprint"]),xy:("PRODUCT",tuple(zz),prod["header_fingerprint"]),0:("ZERO",(),fp(b'N0\n'))}
    a,b=x.bit_length(),y.bit_length()
    base=[a+b,a+b,0,a*b]
    assert base==quote_select(pricing,a,b)
    assert prod["header_sha256"]!=arg["header_sha256"]
    assert len(vals)==3  # The zero description is used by one counterfactual; never initially resident.
    for f in selected:
        k=budget(base,f); exp=expected(base,k,o); got=transaction(base,k,x,y,vals,o)
        assert exp==got
        o["controls"].append({"funding":f,"expected":exp,"subject":got,"agreement":True,
                              "probe_projection":probe_projection(got)})
    count=Counter()
    for name, selectors in pricing.items():
        for i,sel in enumerate(selectors):
            new="One" if sel=="Zero" else "Zero"
            modified=pricing|{name:[*selectors[:i],new,*selectors[i+1:]]}
            altered=quote_select(modified,a,b)
            for f in selected:
                p0,p1=budget(base,f),budget(altered,f)
                for mode,k,want,run in (("fixed",p0,base,altered),("joint",p1,altered,altered),("reader_only",p1,altered,base)):
                    expectation=expected(want,k,o)
                    subject=transaction(run,k,x,y,vals,o)
                    # Explicit arithmetic reference for the observed subject's tariff.
                    assert subject==expected(run,k,o)
                    agree=expectation==subject
                    shared_hide=(mode=="joint" and altered!=base and agree)
                    different=[key for key in expectation if expectation[key]!=subject[key]]
                    eq_proj = probe_projection(expectation)==probe_projection(subject)
                    assert agree==eq_proj, (name,i,f,mode)
                    assert subject["used"]+subject["remaining"]==k
                    count["cells"]+=1
                    count[f"{mode}.{'agreement' if agree else 'disagreement'}"]+=1
                    count[f"{mode}.{subject['status']}"]+=1
                    count["active" if altered!=base else "inactive"]+=1
                    count["joint_false_agreement"]+=shared_hide
                    o["cells"].append({"row":name,"component":KEYS[i],"old":sel,"new":new,
                       "funding":f,"path":mode,"active":altered!=base,"same_observation":agree,
                       "false_shared_agreement_vs_documented_rule":shared_hide,
                       "changed_fields":different,"expected":expectation,"subject":subject,
                       "expected_probe_projection":probe_projection(expectation),
                       "subject_probe_projection":probe_projection(subject)})
    for tag in ("truncate_32bit","exponent_is_width","quote_without_product",
                "duplicate_argument_node","drop_decimal_group","build_on_shortfall"):
        f="one-less" if tag=="build_on_shortfall" else "exact"
        q=quote_select(pricing,65536,65536) if tag=="exponent_is_width" else base
        k=budget(base,f)
        reference=expected(base,k,o)
        variant=transaction(q,k,x,y,vals,o,tag)
        diff=[key for key in reference if reference[key]!=variant[key]]
        assert diff
        o["mutants"].append({"tag":tag,"funding":f,"changed_fields":diff,
                            "expected":reference,"altered":variant,
                            "probe_projection_diff":probe_projection(reference)!=probe_projection(variant)})
    o["counts"]=dict(sorted(count.items()))
    return o

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--public-root",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--write",type=Path)
    group.add_argument("--check",type=Path)
    opts=p.parse_args()
    verify_inputs(opts.public_root,opts.manifest)
    packet=evidence(opts.public_root)
    data=(json.dumps(packet,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    if opts.write:
        opts.write.write_bytes(data)
    else:
        assert opts.check.read_bytes()==data
    print(json.dumps(packet["counts"],sort_keys=True))
    for name in ("operand","product"):
        print(name,json.dumps(packet[name],sort_keys=True))
    print("digit pairs",packet["limb_pairs"],"mutations",len(packet["mutants"]),"packet bytes",len(data))

if __name__ == "__main__":
    main()
