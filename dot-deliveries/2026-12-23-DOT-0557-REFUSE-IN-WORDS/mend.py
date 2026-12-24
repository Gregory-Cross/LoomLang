import pathlib,difflib,os,shutil,sys
q=pathlib.Path(__file__).resolve().parents[1]
for ed in ('e3','e4'):
 src=q/ed;dst=q/(ed+'-fixed')
 if not dst.exists():shutil.copytree(src,dst,copy_function=os.link)
 rel='compiler/m2/machine/a1_emit.py';p=dst/rel;before=(src/rel).read_text();s=before
 s=s.replace('    d=decode(raw)\n    name=edition_name(d["context"]["descriptors"]["profile"])','''    d=decode(raw)
    require(type(d) is dict, "start object")
    require(type(d.get("context")) is dict, "context object")
    require(type(d["context"].get("descriptors")) is dict, "descriptors object")
    require(type(d["context"]["descriptors"].get("profile")) is str, "profile text")
    name=edition_name(d["context"]["descriptors"]["profile"])''',1)
 k='    c,declared,stop=d["context"],d["declarations"],d["context"]["schedule"]'
 s=s.replace(k,'''    c=d["context"]
    require(set(c)=={"admission","admission_map","build","descriptors","export","program","schedule","scope"}, name+" context members")
    require(all(type(c[k]) is str for k in ("admission","admission_map","build","export","program","scope")), name+" context text")
    descriptors=c["descriptors"]
    require(set(descriptors)=={"canonical","hash","profile"} and all(type(v) is str for v in descriptors.values()), name+" descriptor members")
    require(all(type(d[k]) is str for k in ("batch","start")), name+" start key text")
    require(type(d["admissions"]) is dict and all(type(v) is str for v in d["admissions"].values()), name+" admission map")
    require(type(d["grant"]) is dict and set(d["grant"])<={"W","C"} and all(type(v) is int and v>=0 for v in d["grant"].values()), name+" grant")
    require(type(d["pool"]) is dict, name+" pool object")
    def selection(x):
        return type(x) is list and len(x)==3 and type(x[0]) is str and type(x[1]) is str and type(x[2]) is int and x[2]>=0
    require(selection(d["selection"]), name+" selection")
    c,declared,stop=c,d["declarations"],c["schedule"]''',1)
 s=s.replace('    require(type(d["offered"]) is list and len(d["offered"])==1,name+" one offered handle")','''    if type(stop) is dict:
        require(selection(stop["selection"]) and stop["after"] in ("before-quote","hold","commit") and type(stop["cause"]) is str, name+" schedule parts")
    require(type(d["offered"]) is list and len(d["offered"])==1 and type(d["offered"][0]) is str,name+" one offered handle")''',1)
 # At prepare, validate local document shape before subject construction; do not add semantic grounds.
 cond='edition_name(profile)=="E3"' if ed=='e3' else 'edition_name(profile) in LATER'
 s=s.replace('        subject=a2_subject.record(d)',f'        if {cond}:\n            choices.document(d)\n        subject=a2_subject.record(d)',1)
 # The legacy path can still be selected by a damaged profile; constrain shared safe accesses without altering typed supported data.
 s=s.replace('    if name=="E1":\n        return d','''    if name=="E1":
        require(type(d.get("program")) is dict and type(d["program"].get("definitions")) is dict, "program definitions")
        require(type(d.get("pool")) is dict, "pool object")
        return d''',1)
 assert s!=before
 temp=p.with_suffix('.new');temp.write_text(s);temp.replace(p)
 dif=''.join(difflib.unified_diff(before.splitlines(True),s.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
 # pool entry guard at local access, not a catcher; range and root admission remain runtime responsibilities
 rel='compiler/m2/machine/a2_subject.py';p=dst/rel;before=(src/rel).read_text();s=before
 s=s.replace('require(len(value) == 3 and isinstance(value[2], str) and value[1] == len(value[2]) > 0 and not value[2].strip("01"), "pool value")','require(len(value) == 3 and type(value[1]) is int and isinstance(value[2], str) and value[1] == len(value[2]) > 0 and not value[2].strip("01") and (value[1] == 1 or value[2][-1] == "1"), "pool binary value")',1)
 s=s.replace('require(e3 and value[0] == "case" and len(value) == 5 and isinstance(value[4], str), "pool value")','require(e3 and value[0] == "case" and len(value) == 5 and isinstance(value[1], str) and type(value[2]) is int and type(value[3]) is int and isinstance(value[4], str), "pool case value")',1)
 temp=p.with_suffix('.new');temp.write_text(s);temp.replace(p)
 dif+=''.join(difflib.unified_diff(before.splitlines(True),s.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
 (q/'delivery'/f'{ed.upper()}-REFUSE.patch').write_text(dif)
