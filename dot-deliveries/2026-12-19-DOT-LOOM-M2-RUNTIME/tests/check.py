"""Bounded author controls; no native Loom image or OS launcher."""
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

PIN = "59ef6266349dd11985c4d234f4d8b16f2762df45"
root = pathlib.Path(sys.argv[1]).resolve()
assert subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip() == PIN
source = root / "compiler/m2/runtime"
dev = root / "compiler/m2/development"
program = source / "a1_runtime.c"
units = [program, source / "a1_nat.c", source / "m1_nat.c", dev / "a1_differential.c"]
for f in units:
    raw = f.read_bytes()
    assert raw == subprocess.check_output(["git", "-C", root, "show", f"HEAD:{f.relative_to(root)}"])
    print("SHA256",str(f.relative_to(root)),hashlib.sha256(raw).hexdigest())

# Source-classification premise: every failed seed arm flows to one caller status;
# the seed itself does not distinguish host storage from an invalid catalogue.
rt = program.read_text()
seed = rt.split("static bool seed(run *r) {",1)[1].split("static void close_run",1)[0]
assert 'r->pool=calloc(' in seed and 'if (!r->pool) return false;' in seed
assert 'lookup(r,&value)?NULL:make_key(' in seed and 'if (!k) { m1_nat_clear(&value); return false; }' in seed
assert 'if (!seed(&r)) { fail(&r,"catalogue"); goto done; }' in rt
assert 'if (r.fault) status=M1_INVALID;' in rt and 'status=M1_INCOMPLETE;' in rt
child = (root/"compiler/m2/integration/child.c").read_text()
assert 'if (status == M1_INCOMPLETE) return 3;' in child and 'return 2;' in child.split('static int finish(',1)[1].split('int main(',1)[0]
print("SEED source contrast: valid one-value allocation refusal -> code 2; resource arm -> code 3; not injected into a child.")

# A designed short-write outcome, not a reproduction of a real OS failure.
legacy = (source/"m1_records.c").read_text().split("static m1_status publish(",1)[1].split("static void selection(",1)[0]
assert legacy.index("live_stdout(l->length)") < legacy.index("fwrite(") < legacy.index("fflush(")
assert 'return ok ? M1_OK : m1_fail(r, M1_INCOMPLETE' in legacy
observer = (root/"compiler/m2/compare.py").read_text()
assert 'counts["stdout_bytes"] != len(stdout)' in observer
for requested, delivered in [(2,2),(2,1)]:
    before_send_counter = requested
    assert (before_send_counter == delivered) == (requested == delivered)
print("LEGACY source contrast: complete modeled delivery agrees (2/2); short delivery 2/1 fails count despite correctly incomplete outcome. No OS transport run.")

# Corroborate the bounded record tests without a platform-dependent compiler build.
arithmetic = source / "a1_nat.c"
spec = importlib.util.spec_from_file_location("differential",dev/"a1_differential.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
pairs = [(0,0),(1,0),(0,1),(1,1),(6,3),(3,6),((1<<32)-1,1),(1<<32,1),
         (1<<64,1),((1<<97)-1,(1<<33)+1),((1<<512)-1,1),(1,(1<<512)-1)]
inputs = "".join(f"{x} {y}\n" for x,y in pairs).encode()
expected = [module.expected(x,y,add) for x,y in pairs for add in (True,False)]
cc = subprocess.check_output(["cc","--version"],text=True).splitlines()[0]
print(cc)
with tempfile.TemporaryDirectory(prefix="loom-0084-") as temp:
    t = pathlib.Path(temp)
    raw = arithmetic.read_bytes()
    needle = b"a1_bit(ctx,pos,i,v);"
    assert raw.count(needle) == 1
    # Change the diagnostic argument only; the caller still receives the true digit.
    planted = t/"flipped_witness.c"
    planted.write_bytes(raw.replace(needle, b"a1_bit(ctx,pos,i,v ^ 1u);"))
    outputs = []
    for tag, unit in (("base",arithmetic),("trace-only observer flip",planted)):
        binary=t/"arith"
        subprocess.run(["cc","-std=c11","-O2","-Wall","-Wextra","-Werror","-I",source,
                        dev/"a1_differential.c",unit,source/"m1_nat.c","-o",binary],
                       check=True,timeout=30)
        got=subprocess.run([binary],input=inputs,capture_output=True,check=True,timeout=5)
        assert got.stderr == b""
        rows=[tuple(map(int,line.split())) for line in got.stdout.splitlines()]
        assert rows == expected
        outputs.append(got.stdout)
        print(f"PORTABLE {tag}: {len(rows)} exact arithmetic rows pass")
    assert outputs[0]==outputs[1]
    print("WITNESS BLIND SPOT: original harness bytes unchanged after a diagnostic-only flip.")
    # A separately written witness oracle for the smallest benign case.
    inspector=t/"check_witness.c"
    inspector.write_text(r'''
#include "a1_nat.h"
#include <stdio.h>
#include <stdlib.h>
typedef struct { unsigned n, bad; } trace;
void a1_bit(void *ctx, unsigned p, size_t i, unsigned v) {
    trace *t=ctx;
    if (p!=t->n+1 || i!=0 || v!=0) ++t->bad;
    ++t->n;
}
int main(void) {
    m1_nat x={0}, y={0}; a1_quote q; trace t={0};
    if (m1_nat_parse(&x,"0")!=NAT_OK || m1_nat_parse(&y,"0")!=NAT_OK || !a1_price(true,1,1,&q)) return 2;
    size_t w=nat_size_add(&x,&y,&q,&t);
    m1_nat_clear(&x); m1_nat_clear(&y);
    printf("%zu %u %u\n",w,t.n,t.bad);
    return (w!=1 || t.n!=2 || t.bad) ? 1 : 0;
}
''')
    outputs = []
    for tag, unit in (("base",arithmetic),("trace-only observer flip",planted)):
        binary=t/"independent"
        subprocess.run(["cc","-std=c11","-O2","-Wall","-Wextra","-Werror","-I",source,
                        inspector,unit,source/"m1_nat.c","-o",binary],
                       check=True,timeout=30)
        got=subprocess.run([binary],capture_output=True,timeout=5)
        assert got.stderr==b""
        outputs.append((got.returncode,got.stdout))
        print(f"INDEPENDENT WITNESS {tag}: exit {got.returncode}, width/count/wrong_bits {got.stdout.decode().strip()}")
    assert outputs == [(0,b"1 2 0\n"),(1,b"1 2 2\n")]
