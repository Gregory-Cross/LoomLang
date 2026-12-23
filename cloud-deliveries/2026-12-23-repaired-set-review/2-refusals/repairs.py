"""Repair the ONE error that a refused document names, run the decided evaluator on the copy, both observers.
Usage: python3 -I repairs.py REF DOCUMENTS OUT.jsonl     (needs blindcheck.py beside it)"""
import sys,os,json,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import blindcheck
REF,D,OUT=sys.argv[1:4]
G='missing-required-grant'
# name: ([(old bytes, new bytes)], expected ending after the repair). Each old text must stand exactly once.
R={
'a-call-has-no-argument-too-few':([('["call","g",["y"]],','["call","g",["y","y2"]],"y2":["local","f.q"],')],'run'),
'a-call-names-a-definition':([('"absent"','"d"')],'run'),
'a-dead-rule-body-reads-an-unbound-local':([('f.r1.u','f.r1.y')],'run'),
'a-form-of-three-bytes-that-is-too-long':([(b'\xe0\x80\xaf',b'v')],'run'),
'a-grant-is-required':([('"offered":["h"],','"offered":["h"],"grant":{"W":99,"C":99},')],'run'),
'a-literal-names-an-entry':([('"absent"','"n"')],'run'),
'a-literal-outside-the-pool-precedes-a-missing-grant':([('["literal","m"]','["literal","n"]')],G),
'a-number-is-no-string':([('"build":1','"build":"1"')],'run'),
'a-numeral-in-quotes-is-no-natural':([('"99"','99')],'run'),
'a-rule-body-does-not-see-another-rule':([('"e":["local","f.r0.y"]','"e":["local","f.r1.w"]')],'run'),
'a-rule-has-no-other-member':([(',"guard":"z"','')],'run'),
'a-schedule-has-no-other-member':([(',"extra":1','')],'run'),
'a-schedule-names-its-cause':([('"after":"hold"','"after":"hold","cause":"power"')],'run'),
'a-slot-of-the-pool-names-an-entry':([('"absent"','"n"')],'run'),
'a-stop-names-a-written-site':([('["d","y",1]','["d","x",1]')],'run'),
'a-stop-names-no-analysis':([('["d","x",1]','["d","y",1]')],'run'),
'a-subject-does-not-see-the-arm-binding':([('f.x.b0','f.q')],'run'),
'a-wrong-arity-precedes-a-missing-grant':([('["y","z"]],"y":["local","f.q"],"z":["local","f.q"]','["y"]],"y":["local","f.q"]')],G),
'add-is-written-as-prim':([('["add","y","z"]','["prim","add",["y","z"]]')],'run'),
'an-arm-does-not-see-another-arms-binding':([('f.x.b0','f.x.b1')],'run'),
'an-initializer-does-not-see-its-own-let':([('["local","f.x"]','["local","f.q"]')],'run'),
'an-unbound-local-precedes-a-missing-grant':([('f.p','f.q')],G),
'binary-digits-are-0-and-1':([('"21"','"01"')],'run'),
'binary-has-a-digit':([('0,""','1,"0"')],'run'),
'choice-name-has-no-dot-written-as-an-object':([('a.b','ab')],'run'),
'definition-key-has-no-dot':([('f.g','fg')],'run'),
'equal-cases-in-the-pool-are-refused':([('"k":["case","a",2,0','"k":["case","a",2,1')],'run'),
'offered-and-literal-walks-share-one-bound':([('["literal","x15"]','["literal","x14"]')],'run'),
'parameter-has-no-dot':([('q.r','qr')],'run'),
'parameter-has-not-the-name-of-a-site':([('["x"]','["y"]')],'run'),
'parameter-is-not-empty':([('[""]','["q"]')],'run'),
'pattern-variable-is-not-empty':([('""','"y"')],'run'),
'reader-no-control-byte':([(b'a\tb',b'ab')],'run'),
'reader-no-leading-zero':([('01','1')],'run'),
'reader-no-overlong-form':([(b'\xc0\xaf',b'/')],'run'),
'reader-nothing-after-the-document':([('}{}','}')],'run'),
'reserved-grounds-have-a-bound':([('"z",1,1','"option",2,1')],'run'),
'site-key-has-no-dot':([('"a.b":','"ab":'),('"root":"a.b"','"root":"ab"')],'run'),
'the-context-has-no-other-member':([(',"extra":1','')],'run'),
'the-descriptors-have-no-other-member':([(',"extra":1','')],'run'),
'the-entry-has-no-rules':([('"rules":[{"patterns":[["var","y"]],"body":"x"}],',''),('}}}},"sel','},"root":"x"}}},"sel')],'run'),
'the-entry-has-one-parameter':([('["p","q"]','["p"]')],'run'),
'the-export-is-b':([('"export":"c"','"export":"b"')],'run'),
'the-first-operand-of-add-is-an-analysis':([('["k","w"]],"k"','["w","w"]],"k"'),(',"k":["case_of","u","truth",[],"v"],"u":["local","d.p"],"v":["literal","n"]','')],'run'),
'the-grant-has-no-other-member':([(',"E":1','')],'run'),
'the-pool-has-no-cycle':([('0,"t"]','0,"n"]')],'run'),
'the-scope-is-serial-root':([('"parallel"','"serial-root"')],'run'),
'the-screen-passes-a-head-that-is-partly-a-variable':([('"b":["length","o"]','"b":["tuple",["o"]]')],'run'),
'the-second-operand-of-compare-is-an-analysis':([('["w","k"]],"k"','["w","w"]],"k"'),(',"k":["case_of","u","truth",[],"v"],"u":["local","d.p"],"v":["literal","n"]','')],'run'),
'the-second-operand-of-sub-is-an-analysis':([('["w","k"]],"k"','["w","w"]],"k"'),(',"k":["case_of","u","truth",[],"v"],"u":["local","d.p"],"v":["literal","n"]','')],'run'),
'there-are-no-result-maps':([(',"result_maps":{}','')],'run'),
'there-is-no-guard-mode':([(',"guard_mode":"supplied-membership"','')],'run'),
'there-is-no-loop':([('["for","y","z","u"]','["tuple",["y","z","u"]]'),('f.x.y','f.q')],'run'),
'there-is-no-reading':([(',"reading":"metered"','')],'run'),
'there-is-no-rule-mode':([(',"rule_mode":"guard-free-first-match"','')],'run'),
'there-is-no-statement':([(',"statement":null','')],'run'),
'two-fields-share-no-site':([('["y","y"]],','["y","y2"]],"y2":["local","d.p"],')],'run'),
# reports: repaired they must run
'report-a-branch-number-out-of-range':([('[2,"u"]','[1,"u"]')],'run'),
'report-a-choice-declared-twice':([('["a",2],["a",2]','["a",2],["b",2]')],'run'),
'report-a-definition-without-rules':([('"rules":[],"sites":{}','"rules":[{"patterns":[["var","y"]],"body":"z"}],"sites":{"z":["literal","n"]}')],'run'),
'report-a-head-that-is-too-short':([('"patterns":[["var","u"]]','"patterns":[["var","u"],["var","w"]]')],'run'),
'report-a-literal-in-an-uncalled-definition':([('"case","z"','"case","option"')],'run'),
'report-a-missing-row-for-rules':([('a3a-pair','a3b-pair')],'run'),
'report-a-missing-work-grant-alone':([('{"C":9}','{"W":9,"C":9}')],'run'),
'report-a-number-out-of-range-below-a-reserved-root':([('2,2,"n"','2,1,"n"')],'run'),
'report-a-selected-definition-is-unknown':([('["f","x",1]','["d","x",1]')],'run'),
'report-a-selected-let-is-structural':([('["d","x",1]','["d","y",1]')],'run'),
'report-an-analysis-of-no-choice':([('"y","z",[]','"y","truth",[]')],'run'),
}
def run(doc,obs):
    try: d=json.loads(doc); key=d['batch']+'/'+d['start']
    except Exception: key='x/x'
    p=subprocess.run([REF,key,obs,'program-stdin',str(len(doc))],input=doc,capture_output=True,timeout=20)
    if p.returncode: return p.returncode,None,p.stderr.decode(errors='replace').strip()
    last=json.loads(p.stdout.splitlines()[-1])
    return 0,last.get('kind'),(last['report']['cause'] if last.get('kind')=='pre-entry' else next((k for k in('result','failure','stop') if k in last.get('projection',{})),'?'))
if __name__=='__main__':
    names={f[:-5] for f in os.listdir(D)}; bad=0; n=0
    with open(OUT,'w') as out:
        for name,(ed,want) in R.items():
            b=open(D+'/'+name+'.json','rb').read()
            assert b.endswith(b'\n'); b=b[:-1]; c=b
            for o,w in ed:
                o,w=[x if isinstance(x,bytes) else x.encode() for x in(o,w)]
                assert c.count(o)==1,(name,o,c.count(o)); c=c.replace(o,w)
            row=dict(document=name,edits=[[x.decode('latin-1') if isinstance(x,bytes) else x for x in e] for e in ed],expected=want)
            for obs in('ordinary','linked-exact'):
                rc0,_,w0=run(b,obs); rc,k,w=run(c,obs)
                E,Gr,B,_=blindcheck.check(blindcheck.reader(c),obs)
                mine='refused' if E or len(Gr)>1 or B else (Gr[0][0] if Gr else 'run')
                got='refused' if rc else (w if k=='pre-entry' else 'run')
                row[obs]=dict(before=[rc0,w0],after=[rc,k,w],mine=mine,as_expected=got==want==mine)
                n+=1; bad+=got!=want or mine!=want
                if got!=want or mine!=want: print('NOT AS EXPECTED',name,obs,rc,k,w,'mine',mine,E,Gr,B)
            out.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(len(R),'documents',n,'runs',bad,'not as expected')
