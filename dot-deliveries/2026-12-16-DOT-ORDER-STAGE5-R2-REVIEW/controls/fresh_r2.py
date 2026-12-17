#!/usr/bin/env python3
"""Reproduce the two paired staged inventories from the public Git commits and the sealed gate.
Run: python -B fresh_r2.py LOOM_CLONE R2_GATE_DIRECTORY NEW_DIR --bin /ocaml/bin
No native evaluator, linking, author scripts or inferred inventory. Linux; OCaml 5.5.2.
"""
import sys, subprocess, os, hashlib, json, importlib.util, resource, argparse, platform, shutil
from pathlib import Path
from datetime import datetime, timezone

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(path, data):
    with path.open("x", encoding="utf-8",newline="\n") as fp:
        json.dump(data,fp,indent=2,ensure_ascii=False)
        fp.write("\n")

def check(cond, message):
    if not cond: raise AssertionError(message)

def run(cmd, cwd, timeout=120):
    p=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=timeout)
    if p.returncode: raise RuntimeError((cmd,p.returncode,p.stdout[:500],p.stderr[:1500]))
    return p.stdout

def gate_runner(path):
    name='published_runner'
    spec=importlib.util.spec_from_file_location(name,path)
    runner=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    return runner

def main():
    if not __debug__: raise RuntimeError("Requires Python without -O")
    resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
    ap=argparse.ArgumentParser(description=__doc__)
    for arg in ('repo','gate','out'):ap.add_argument(arg,type=Path)
    ap.add_argument('--bin',type=Path)
    a=ap.parse_args()
    repo,gate,out=(x.resolve() for x in (a.repo,a.gate,a.out))
    if a.bin:os.environ['PATH']=str(a.bin.resolve())+os.pathsep+os.environ['PATH']
    out.mkdir(parents=True)
    def git(*args): return run(['git',*args],repo)
    post=git('rev-parse','9f422ca').decode().strip()
    hist=git('rev-parse','a985a7a').decode().strip()
    base=git('rev-parse','1c56c6e^').decode().strip()
    stage5=git('rev-parse','1c56c6e').decode().strip()
    check(not git('diff','--exit-code',hist,stage5,'--','reference/'),'different reference')
    recorded={'platform':platform.platform(),'python':platform.python_version(),'start':datetime.now(timezone.utc).isoformat(),
              'post':post,'historical':hist,'base':base,'stage5':stage5,'profiles':{},'tool_versions':{}}
    for exe in ('ocaml','ocamlc','ocamldep'):
        recorded['tool_versions'][exe]=run([exe,'-version'],out).decode().strip()
    print('compiler',recorded['tool_versions'],flush=True)
    tools=out/'tools';tools.mkdir()
    for k in ('stage5.py','edition5.json','baseline5.txt'): shutil.copyfile(gate/k,tools/k)
    for k in ('scan2.ml','controls2.ml','edition4.json','stage4.py'):
        (tools/k).write_bytes(git('show',f'{post}:reference/ocaml/tools/written-order/{k}'))
    ed=json.loads((tools/'edition5.json').read_bytes())
    old=json.loads((tools/'edition4.json').read_bytes())
    check(old['check']==ed['rewrite'],'preimage differs from accepted edition 4')
    for v in (ed,old):
        for name,h in v['tools'].items():check(digest(tools/name)==h,name)
    check(git('rev-parse','HEAD').decode().strip()==post, 'requires pinned checkout')
    check(all('5.5.2' in v for v in recorded['tool_versions'].values()),'requires OCaml 5.5.2')
    check({pr:len(ed['check']['flags'][pr]) for pr in ('regular','probe')}=={'regular':9,'probe':11},'unexpected counts')
    recorded['tools']={p.name:digest(p) for p in sorted(tools.iterdir())}
    def scan(d,target,stems):
        cmd=['ocaml','-noinit','-noprompt','-I','+compiler-libs','ocamlcommon.cma',str(tools/'scan2.ml'),str(target),*stems]
        run(cmd,d)
        return {'sha256':digest(target),'bytes':target.stat().st_size,'summary':target.read_text().splitlines()[0]}
    for mode,rev in [('check',post),('rewrite',base)]:
        wd=out/mode
        root=wd/'root';typed=wd/'typed';scans=wd/'scans'
        for p in (root/'src',typed,scans):p.mkdir(parents=True)
        paths={'run.py'}|set(git('ls-tree','--name-only','-r',rev,'reference/ocaml/src').decode().replace('reference/ocaml/','').splitlines())
        check(paths==set(ed[mode]['sources']),'source set drift')
        for path in sorted(paths):
            f=root/path
            f.write_bytes(git('show',f'{rev}:reference/ocaml/{path}'))
            check(digest(f)==ed[mode]['sources'][path],path)
        runner=gate_runner(root/'run.py')
        for profile in ('regular','probe'):
            dest=typed/profile; dest.mkdir()
            locks=runner.lock_entries(runner.SOURCE_LOCK+runner.SWITCH_LOCKS[profile],18)
            names=runner.stage_sources(dest,profile=='probe',locks)
            staged={name:digest(dest/name) for name in names}
            check(staged==ed[mode]['staged'][profile],(mode,profile,'stage digest mismatch'))
            order=run(['ocamldep','-sort',*names],dest).decode().split()
            check(len(order)==18 and sorted(order)==sorted(names),'compile order')
            run(['ocamlc','-bin-annot','-c',*order],dest)
            result=scan(dest,scans/(profile+'.tsv'),runner.MODULES)
            print(mode,profile,result,flush=True)
            check(result['sha256']==ed[mode]['tsv'][profile],(mode,profile,'inventory mismatch'))
            recorded['profiles'][mode+'-'+profile]={'staged':staged,'compile_order':order,'scan_stems':runner.MODULES,'scan':result}
        cmd=[sys.executable,'-B',str(tools/'stage5.py'),mode,str(root),str(typed),str(scans)]
        if mode=='rewrite':cmd.append(str(out/'replay'))
        stdout=run(cmd,out)
        recorded[mode+'_stdout']=stdout.decode()
        print(mode,'passed:',stdout.decode(),flush=True)
    for path,h in ed['historical_check']['sources'].items():
        check(hashlib.sha256(git('show',f'{hist}:reference/ocaml/{path}')).hexdigest()==h,path)
    for path,h in ed['result'].items():
        check(digest(out/'replay'/path)==h and (out/'replay'/path).read_bytes()==git('show',f'{hist}:reference/ocaml/{path}'),path)
    ledger=json.loads((out/'replay/offsets.json').read_bytes())
    recorded['replay']={'matching_current':[path for path,h in ed['result'].items() if h==ed['check']['sources'][path]],'matching_historical':list(ed['result']),'digests':ed['result'],'ledger_sha256':digest(out/'replay/offsets.json'),
                        'plans':len(ledger['plans']),'ranges':len(ledger['ranges']),
                        'operand_count':sum(len(x['args']) for x in ledger['plans']),
                        'flag_counts':{pr:sum(len(x['profiles'].get(pr,[])) for x in ledger['plans']+ledger['retained']) for pr in ('regular','probe')},
                        'retained':ledger['retained']}
    print(recorded['replay'],flush=True)
    check(len(ledger['plans'])==141 and len(ledger['retained'])==1 and ledger['retained'][0]['line']==3915,'unexpected ledger')
    recorded['check_flag_counts']={pr:len(ed['check']['flags'][pr]) for pr in ('regular','probe')}
    c=out/'controls';c.mkdir()
    shutil.copyfile(tools/'controls2.ml',c/'controls.ml')
    run(['ocamlc','-bin-annot','-c','controls.ml'],c)
    result=scan(c,c/'controls.tsv',['controls'])
    marked={}
    for n,l in enumerate((c/'controls.ml').read_text().splitlines(),1):
        if '(* refuse ' in l:marked[n]=[l.split('(* refuse ')[1].split()[0]]
        if '(* pass *)' in l:marked[n]=[]
    actual={n:[] for n in marked}
    for l in (c/'controls.tsv').read_text().splitlines():
        if not l.startswith('P\t'):continue
        _,file,a,b,lin,col,kind,ghost,*args=l.split('\t')
        mask=[int(a.split(',')[2]) for a in args]; inc=31 if any(m&4 for m in mask) else 15
        if sum(bool(m&inc) for m in mask)>=2:actual[int(lin)].append(kind)
    check(actual==marked and len(marked)==23,('scanner controls',marked,actual))
    recorded['controls']={'scan':result,'marked':marked,'actual':actual,'pass':sum(not v for v in marked.values()),'refuse':sum(bool(v) for v in marked.values())}
    recorded['end']=datetime.now(timezone.utc).isoformat()
    write(out/'fresh_r2.json',recorded)
    print('OK',recorded['controls']['pass'],recorded['controls']['refuse'],flush=True)

if __name__=='__main__':main()
