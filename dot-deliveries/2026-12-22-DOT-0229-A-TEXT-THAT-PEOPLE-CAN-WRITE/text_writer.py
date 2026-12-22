"""Independent document traversal/pretty printing; no reader imports."""
import json
def print_document(raw):
    doc=json.loads(raw)
    if doc["builtin_pool"] or len(doc["offered"])!=1:
        raise ValueError("outside canonical input subset")
    pool=doc["pool"]
    def val(label):
        v=pool[label]
        if isinstance(v,int):return str(v)
        if v[0]=="tuple":return "tuple("+", ".join(val(l) for l in v[1])+")"
        if v[0]=="case":return f"{v[1]}.{v[3]}("+val(v[4])+")"
        raise ValueError("outside decimal/compound pool subset")
    out=[f"{name} has {k} cases;" for name,k in doc["declarations"]]
    out.extend(["input "+val(doc["admissions"][doc["offered"][0]])+";","entry "+doc["program"]["entry"]+";"])
    for d,definition in doc["program"]["definitions"].items():
        params=definition["parameters"];sites=definition["sites"];used=set(params)
        def collect(p):
            if p[0]=="var":used.add(p[1])
            else:
                for c in p[3]:collect(c)
        for r in definition.get("rules",[]):
            for p in r["patterns"]:collect(p)
        def fresh(base):
            s=base
            while s in used:s+="_"
            used.add(s);return s
        def render(s,env):
            n=sites[s];k=n[0]
            if k=="local":return env[n[1]]
            if k=="literal":
                v=val(n[1]);return v if isinstance(pool[n[1]],int) else "literal "+v
            if k=="let":
                nm=fresh("L_"+s)
                return "let "+nm+" = "+render(n[1],env)+"; "+render(n[2],{**env,d+"."+s:nm})
            if k=="case_of":
                subject=render(n[1],env);arms=[]
                for i,(j,b) in enumerate(n[3]):
                    nm=fresh(f"A_{s}_{i}")
                    arms.append(f"{n[2]}.{j}({nm}) => "+render(b,{**env,f"{d}.{s}.b{i}":nm})+";")
                if n[4] is not None:arms.append("else => "+render(n[4],env)+";")
                return "case "+subject+" of "+n[2]+" { "+" ".join(arms)+" }"
            if k=="case":return f"{n[1]}.{n[2]}("+render(n[3],env)+")"
            if k=="tuple":f="tuple";args=n[1]
            elif k in ("prim","call"):f=n[1];args=n[2]
            elif k in ("length","get"):f=k;args=n[1:]
            else:raise ValueError("outside E3 term vocabulary")
            return f+"("+", ".join(render(a,env) for a in args)+")"
        def pat(p,env,i):
            if p[0]=="var":
                env[f"{d}.r{i}.{p[1]}"]=p[1];return p[1]
            return f"{p[1]}.{p[2]}("+", ".join(pat(c,env,i) for c in p[3])+")"
        sig=d+"("+", ".join(params)+")"
        if "root" in definition:
            out.append(sig+" = "+render(definition["root"],{d+"."+n:n for n in params})+";")
        else:
            out.append("rules "+sig+" {")
            for i,r in enumerate(definition["rules"]):
                env={};pats=", ".join(pat(p,env,i) for p in r["patterns"])
                out.append("  ("+pats+") = "+render(r["body"],env)+";")
            out.append("}")
    return "\n".join(out)+"\n"
