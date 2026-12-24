"""Tests of run.py itself, with small programs that crash, hang, write too much or play an evaluator."""
import hashlib, os, pathlib, shutil, subprocess, sys, tempfile, unittest
from unittest import mock
import public, run

FAKE = """import sys,time
mode,arg=sys.argv[1:3]
assert arg=='literal "quote" and blanks'
if mode=='hang':
    while True:time.sleep(1)
if mode=='oversize':
    while True:sys.stdout.buffer.write(b'x'*65536);sys.stdout.buffer.flush()
raw=sys.stdin.buffer.read()
if mode=='early':sys.exit(0)
if mode=='stderr':sys.stderr.buffer.write(b'bad')
if mode=='crlf':raw=raw.replace(b'\\n',b'\\r\\n')
if mode=='bad-exit':sys.exit(7)
sys.stdout.buffer.write(raw)
"""
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="second set ")
        self.path=pathlib.Path(self.temp.name)/"program with spaces.py"
        self.path.write_text(FAKE,encoding="utf-8")
        self.args=[sys.executable,"-B",str(self.path)]
        self.raw=b"line 1\nline 2\n"
        self.want=dict(exit=0,bytes=len(self.raw),sha256=hashlib.sha256(self.raw).hexdigest())
    def tearDown(self):self.temp.cleanup()
    def check(self,mode,expect,deadline=3,cap=100000):
        got=run.capture([*self.args,mode,'literal "quote" and blanks'],self.raw,deadline,cap)
        self.assertEqual(run.compare(self.want,got),expect)
    def test_space_and_quote(self):self.check("ok","MATCH")
    def test_crlf(self):self.check("crlf","DIFFERENT")
    def test_early(self):self.check("early","DIFFERENT")
    def test_stderr(self):self.check("stderr","DIFFERENT")
    def test_bad_exit(self):self.check("bad-exit","DIFFERENT")
    def test_time_limit(self):self.check("hang","NOT RUN time limit",.3)
    def test_size_limit(self):self.check("oversize","NOT RUN size limit",3,1000)
    def test_cli_failure_codes(self):
        p=pathlib.Path(run.__file__)
        for mode,flag,value,needle in (("hang","--timeout",".3","NOT RUN time limit"),
                                       ("oversize","--max-bytes","1000","NOT RUN size limit"),
                                       ("early","--timeout","3","DIFFERENT"),
                                       ("crlf","--timeout","3","DIFFERENT")):
            got=subprocess.run([sys.executable,"-B",str(p),"--case","get-33-16","--observer","ordinary",
                                flag,value,"--",*self.args,mode,'literal "quote" and blanks'],
                               capture_output=True,timeout=10)
            self.assertEqual(got.returncode,1)
            self.assertIn(needle.encode(),got.stdout)
    def test_unknown_case_refuses(self):
        got=subprocess.run([sys.executable,"-B",run.__file__,"--case","does-not-exist",
                            "--",*self.args,"ok",'literal "quote" and blanks'],capture_output=True,timeout=10)
        self.assertNotEqual(got.returncode,0)
    def test_unlaunchable(self):
        got=run.capture([str(pathlib.Path(self.temp.name)/"no executable")],self.raw,1,4096)
        self.assertEqual(run.compare(self.want,got),"EXEC ERROR")
    def verdict(self,*args,status="COMPLETE"):
        rows=run.load(); by={(raw,o):r[o] for r,_,raw in rows.values() for o in run.OBSERVER}
        def fake(argv,raw,timeout,cap):
            want=by[raw,argv[2]]; return dict(exit=want["exit"],bytes=want["bytes"],sha256=want["sha256"],stderr_bytes=0,status=status,seconds=0)
        with mock.patch.object(run,"capture",fake), mock.patch("builtins.print") as said:
            return run.main([*args,"--","x"]), said.call_args.args[0]
    def test_only_the_whole_set_passes(self):
        self.assertEqual(self.verdict(),(0,"PASS: 140 of 140 runs match, 140 in the set"))
        self.assertEqual(self.verdict("--case","let-11"),(3,"NOT THE WHOLE SET: 2 of 2 runs match, 140 in the set"))
        self.assertEqual(self.verdict("--observer","ordinary")[0],3)
        self.assertEqual(self.verdict(status="NOT RUN time limit")[0],1)
    def test_a_damaged_set_runs_nothing(self):
        for name in ("answers.jsonl","documents/let-11.json"):
            for change in (lambda p:p.write_bytes(p.read_bytes()[:-1]), os.remove):
                there=pathlib.Path(self.temp.name)/"copy"
                shutil.copytree(run.HERE,there,ignore=shutil.ignore_patterns("__pycache__")); change(there/name)
                got=subprocess.run([sys.executable,"-B",str(there/"run.py"),"--",*self.args,"ok","x"],capture_output=True,timeout=10)
                self.assertEqual((got.returncode,got.stdout,got.stderr[:9]),(2,b"",b"SET ERROR")); shutil.rmtree(there)
    def test_a_renewed_digest_does_not_help(self):
        """Somebody empties the set, or adds, repeats or drops a line, and writes the new digest into run.py."""
        old=(run.HERE/"answers.jsonl").read_bytes(); lines=old.splitlines(True)
        for data in (b"",b"".join(lines[1:]),b"".join(lines+lines[:1]),b"".join(lines[1:]+lines[1:2])):
            there=pathlib.Path(self.temp.name)/"copy"
            shutil.copytree(run.HERE,there,ignore=shutil.ignore_patterns("__pycache__")); (there/"answers.jsonl").write_bytes(data)
            code=(there/"run.py").read_text(encoding="utf-8").replace(run.ANSWERS,hashlib.sha256(data).hexdigest()); (there/"run.py").write_text(code,encoding="utf-8")
            for tool in ("run.py","public.py"):
                got=subprocess.run([sys.executable,"-B",str(there/tool),"--",*self.args,"ok","x"],capture_output=True,timeout=10)
                self.assertEqual((got.returncode,got.stdout,got.stderr[:9]),(2,b"",b"SET ERROR"))
            shutil.rmtree(there)
    WANT={"end":"returned","result":1,"paid":{"work":3,"construction":0}}
    def test_public_line(self):
        good=b'{"paid":{"construction":0,"work":3},"result":1,"end":"returned"}\n'; done=dict(status="COMPLETE",exit=0,stderr_bytes=0)
        self.assertEqual(public.judge(self.WANT,done,good),"SAME ANSWER")
        for bad in (b"",b"\n",good+good,good[:-3],good[:-2]+b',"note":1}\n',good.replace(b'"result":1',b'"result":2'),good.replace(b'"result":1',b'"result":1.0'),
                    good.replace(b'"result":1',b'"result":true'),good.replace(b'"result":1',b'"result":"1"'),good.replace(b'"result":1,',b""),good.replace(b'"result":1',b'"result":2,"result":1'),
                    good.replace(b'"work":3',b'"work":4'),good.replace(b"returned",b"cut"),b"[1]\n",b"\xff\n"):
            self.assertEqual(public.judge(self.WANT,done,bad)[:9],"DIFFERENT",bad)
        for change in (dict(exit=1),dict(stderr_bytes=1),dict(status="NOT RUN time limit")): self.assertNotEqual(public.judge(self.WANT,{**done,**change},good),"SAME ANSWER")
    def public_verdict(self,*args,lie=False):
        rows=run.load(); answers={(raw,o):r[o]["answer"] for r,_,raw in rows.values() for o in run.OBSERVER}
        def fake(argv,raw,timeout,cap,keep):
            answer=public.expected(answers[pathlib.Path(argv[-1]).read_bytes(),"linked-exact" if "--linked-exact" in argv else "ordinary"])
            if lie and answer.get("result")==2**130: answer["paid"]["work"]=562
            keep+=public.text(answer).encode(); return dict(status="COMPLETE",exit=0,stderr_bytes=0)
        with mock.patch.object(run,"capture",fake), mock.patch("builtins.print") as said:
            return public.main([*args,"--","x"]), said.call_args.args[0]
    def test_public_is_never_a_pass(self):
        for args,lie,code,word in (((),False,4,"ANSWERS ONLY: 140 of 140"),((),True,1,"FAILED: 138 of 140"),(("--case","let-11"),False,3,"NOT THE WHOLE SET: 2 of 2")):
            got,last=self.public_verdict(*args,lie=lie); self.assertEqual(got,code)
            self.assertTrue(last.startswith(word),last); self.assertIn("RECORDS NOT COMPARED",last); self.assertNotIn("PASS",last)
if __name__=="__main__":unittest.main(verbosity=2)
