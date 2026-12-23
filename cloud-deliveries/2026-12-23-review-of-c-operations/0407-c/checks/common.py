"""Builds a folder with nat7.c/h as a shared library and calls it from Python. Own check, not the author's."""
import ctypes as C, os, re, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__))
WARN='-std=c11 -Wall -Wextra -Werror -pedantic -Wconversion -Wshadow -Wstrict-prototypes'.split()
class Nat(C.Structure): _fields_=[('count',C.c_size_t),('limbs',C.POINTER(C.c_uint32))]
P=C.POINTER(Nat)
OPS=('mul','divmod','and','or','xor','shl','shr')
def split(src): return 'n7_size_mul' in open(src+'/nat7.h').read()
def build(src,runtime,out,cc,opt,edit=None,flags=()):
    os.makedirs(out,exist_ok=True)
    text=open(src+'/nat7.c').read()
    if edit: text=edit(text)
    c=out+'/nat7.c'; open(c,'w').write(text)
    new=split(src)
    files=[c,runtime+'/m1_nat.c']+([runtime+'/a1_nat.c',HERE+'/shim.c',HERE+'/hook.c'] if new else [HERE+'/hook.c'])
    so=out+'/nat7.so'
    subprocess.run([cc,*WARN,*flags,'-'+opt,'-shared','-fPIC','-I'+src,'-I'+runtime,*files,'-o',so],check=True)
    return Lib(so,'t7_' if new else 'n7_')
class Lib:
    def __init__(self,so,prefix):
        self.lib=C.CDLL(so); self.f={}
        for op in OPS:
            f=getattr(self.lib,prefix+op); f.restype=C.c_bool
            f.argtypes=[P]*(4 if op=='divmod' else 3); self.f[op]=f
        self.clear=self.lib.m1_nat_clear; self.clear.argtypes=[P]
        self.why=C.c_int.in_dll(self.lib,'why') if prefix=='t7_' else None
    def call(self,op,X,Y):
        """The numbers, or None if refused. Checks canonical form and that a refusal leaves the destinations empty."""
        z=[Nat() for _ in range(2 if op=='divmod' else 1)]
        ok=self.f[op](*map(C.byref,z),C.byref(X),C.byref(Y))
        if not ok:
            assert all(not n.count and not n.limbs for n in z),'refusal left something'
            return None
        out=[value(n) for n in z]
        for n in z: self.clear(C.byref(n))
        return tuple(out) if op=='divmod' else out[0]
def nat(v):
    n=max(1,(v.bit_length()+31)//32)
    a=(C.c_uint32*n).from_buffer_copy(v.to_bytes(4*n,'little'))
    return Nat(n,C.cast(a,C.POINTER(C.c_uint32))),a
def value(n):
    assert n.count and (n.count==1 or n.limbs[n.count-1]),'not canonical'
    return int.from_bytes(C.string_at(n.limbs,4*n.count),'little')
def want(op,x,y):
    if op=='mul': return x*y
    if op=='divmod': return divmod(x,y) if y else (0,x)
    if op=='and': return x&y
    if op=='or': return x|y
    if op=='xor': return x^y
    if op=='shl': return 0 if not x else x<<y
    return 0 if y>=x.bit_length() else x>>y
