"""Enumerate potential refusal call sites from bound ML source, not proof of reachability."""
import pathlib,re,json,sys
q=pathlib.Path(sys.argv[1]);d=q/'delivery'
# Strip nested comments, respecting string literals; retain offsets/line counts.
def strip_comments(s):
    out=list(s);i=0;depth=0;quoted=False
    while i<len(s):
        if depth:
            if s.startswith('(*',i):
                depth+=1;out[i]=out[i+1]=' ';i+=2;continue
            if s.startswith('*)',i):
                depth-=1;out[i]=out[i+1]=' ';i+=2;continue
            if s[i]!='\n':out[i]=' '
            i+=1;continue
        if quoted:
            if s[i]=='\\':i+=2;continue
            if s[i]=='"':quoted=False
            i+=1;continue
        if s.startswith('(*',i):
            depth=1;out[i]=out[i+1]=' ';i+=2;continue
        if s[i]=='"':quoted=True
        i+=1
    # Some OCaml character literals include quotes; do not silently trust stripping for all files.
    return ''.join(out)
sink=re.compile(r'\b(?:fail_at|fail|bad|error|supplied_error|at_error|unexpected_tag|argument_error|invalid_arg|failwith|reject)\b')
strlit=re.compile(r'"(?:\\.|[^"\\])*"')
def category(msg):
 m=msg.lower()
 if any(x in m for x in ['natural','binary','digit','width','zero','decimal']):return 'Use a nonnegative canonical number; check digit count and the natural descriptor.'
 if any(x in m for x in ['unknown member','missing member','missing field','reserved name','expected object','expected an object']):return 'Check the required field spelling and copy the matching object shape from a working start.'
 if any(x in m for x in ['array','elements','form','tag','expected a string','expected string']):return 'Check the tagged array against the documented form, its arity and field kinds.'
 if 'profile' in m or 'trial' in m or 'mode' in m or 'reading' in m:return 'This operation or declaration may be outside the chosen trial. Check profile and required mode; do not change them blindly.'
 if any(x in m for x in ['definition','site','local','scope','binder','parameter','argument','occurrence','root','pool','reference','handle']):return 'Check the named reference, binder and position against the exact definition/pool/argument list at the indicated path.'
 if any(x in m for x in ['byte','comma','expected ','string','sequence','utf','member']):return 'Check the indicated byte/path, punctuation and UTF-8; repair against a known-good document.'
 if any(x in m for x in ['bound','limit','too many','range']):return 'Reduce size or use a valid in-range index; this may be a tool limit rather than a syntax error.'
 return 'Check the named constraint and location in the input guide; if the document is valid, retain the exact diagnostic for the maintainer.'
results=[json.loads(x) for x in (q/'results.jsonl').read_text().splitlines()]+[json.loads(x) for x in (q/'linked.jsonl').read_text().splitlines()]
observed={}
for x in results:
 if x['stderr']:
    msg=x['stderr'].strip().removeprefix('program: ').removeprefix('start document: ')
    msg=re.split(r' at (?:byte |/|argv\[|<document>)',msg)[0]
    observed.setdefault(msg,[]).append(x['file'])
rows=[]
for p in sorted((q/'inputs/reference/ocaml/src').glob('*.ml')):
    # Raw lexical scan: include possible false positives instead of dropping real sinks due to quotes in char literals.
    lines=p.read_text().splitlines()
    for n,line in enumerate(lines,1):
        if not sink.search(line):continue
        # Strip single-line probe instrumentation only from evidence sample where possible.
        if line.lstrip().startswith('(*') and not '*)' in line:continue
        lits=strlit.findall(line)
        if not lits and n<len(lines):lits=strlit.findall(lines[n])
        if not lits: continue
        # last literal is likely message but not guaranteed; full source line + all strings retained.
        sample=' | '.join(lits)
        internal=bool(re.search(r'\b(?:invalid_arg|failwith)\b',line)) and p.name not in ('driver.ml','admission.ml')
        candidates=[]
        for lit in lits:
            text=lit[1:-1]; rg=re.escape(text); rg=re.sub(r'\\%(?:s|d|S|c)',r'.+',rg); rg=rg.replace('%s','.+').replace('%d','.+').replace('%S','.+').replace('%c','.+')
            if len(text)>4:
                for msg,files in observed.items():
                    if re.search(rg,msg):candidates+=files
        best=min(set(candidates),key=lambda f:((d/'starts'/f).stat().st_size,f)) if candidates else ''
        rows.append(dict(file=p.name,line=n,strings=sample,source=line.strip(),class_='internal invariant candidate' if internal else 'potential refusal sink',observed_start=best,reachability='observed family candidate; exact call-site not proven' if best else 'NOT RUN / reachability unknown',repair='Do not try to trigger an internal invariant. Preserve the diagnostic and report it.' if internal else category(sample)))
with (d/'SOURCE-INVENTORY.jsonl').open('w') as f:
 for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(rows),'candidate source rows',sum(bool(r['observed_start']) for r in rows),'mapped candidates',sum(r['class_'].startswith('internal') for r in rows),'internal')
