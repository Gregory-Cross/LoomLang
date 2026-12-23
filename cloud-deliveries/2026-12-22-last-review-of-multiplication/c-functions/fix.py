"""Writes a copy of a4_nat.c with the reviewer's PROPOSED replacements. usage: fix.py SOURCES OUT"""
import sys
t = open(sys.argv[1] + "/a4_nat.c").read()
def put(old, new):
    global t
    assert t.count(old) == 1, old
    t = t.replace(old, new)
put("""    a4_reads(ctx,1,0,a-1,A4_COLUMN);
    a4_reads(ctx,2,0,b-1,A4_COLUMN);
    return true;""", """    a4_reads(ctx,1,0,zero ? 0 : a-1,A4_COLUMN); /* the columns of the result: 0..min(a,c)-1, and c >= max(a,b) unless a factor is 0 */
    a4_reads(ctx,2,0,zero ? 0 : b-1,A4_COLUMN);
    return true;""")
put("""bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
    if (z->count!=(shift->width-1)/32+1) return false;""", """bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
    size_t a;
    if (m1_nat_width(x,&a) || shift->zero!=m1_nat_zero(x) || shift->width!=(shift->zero ? 1 : a+shift->amount)) return false;
    if (z->count!=(shift->width-1)/32+1) return false;""")
put("""bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
    if (z->count!=(shift->width-1)/32+1) return false;""", """bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
    size_t a;
    if (m1_nat_width(x,&a) || (shift->zero ? shift->width!=1 : shift->amount>=a || shift->width!=a-shift->amount)) return false;
    if (z->count!=(shift->width-1)/32+1) return false;""")
put("    if (z->count>1 && !z->limbs[z->count-1]) return false;\n    a4_reads(ctx,1,0,shift", "    a4_reads(ctx,1,0,shift")
put("    if (z->count>1 && !z->limbs[z->count-1]) return false;\n    a4_reads(ctx,1,shift", "    a4_reads(ctx,1,shift")
open(sys.argv[2], "w").write(t)
