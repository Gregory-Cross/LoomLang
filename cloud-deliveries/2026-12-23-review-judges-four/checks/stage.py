import runpy,sys,json,pathlib,hashlib
P=pathlib.Path
for t in sys.argv[1:]:
    src=P('wt-'+t)/'reference/ocaml/run.py'; r=runpy.run_path(str(src)); out=P('probe-'+t).resolve(); out.mkdir(exist_ok=True)
    locks=r['lock_entries'](r['SOURCE_LOCK']+r['SWITCH_LOCKS']['probe'],18) 
    names=r['stage_sources'](out,True,locks)
    for n in names:
        if n in r['PROBE_SOURCES']: assert r['binding'](out/n,n)==r['expected_binding'](n,r['PROBE_SOURCES'][n]),n
    rows=[dict(path=n,bytes=len((out/n).read_bytes()),sha256=hashlib.sha256((out/n).read_bytes()).hexdigest()) for n in names]
    (out/'build.json').write_text(json.dumps(dict(profile='probe',source_inputs=rows))); print(t,len(rows))
