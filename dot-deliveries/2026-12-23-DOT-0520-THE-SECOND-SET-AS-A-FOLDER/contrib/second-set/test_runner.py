"""Portable transport tests with small planted subprocess faults; no semantic evaluator."""
import hashlib, importlib.util, pathlib, subprocess, sys, tempfile, unittest
import run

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
if __name__=="__main__":unittest.main(verbosity=2)
