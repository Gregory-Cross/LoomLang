"""Apply exact scoped source edits to a verified copy, never edit original."""
from pathlib import Path
import sys
p=Path(sys.argv[1]); f=p/'loom.js'; s=f.read_text()
def sub(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:100],s.count(a),n)
 s=s.replace(a,b)
sub('  class DocumentError extends Error {}','  class DocumentError extends Error {}\n  class BrowserLimit extends Error {}')
sub('const PRIMITIVES = ["add", "sub", "compare"];','const OLD_PRIMITIVES = ["add", "sub", "compare"];\n  const NEW_PRIMITIVES = ["mul", "divmod", "shl", "shr", "and", "or", "xor"];\n  const PRIMITIVES = [...OLD_PRIMITIVES, ...NEW_PRIMITIVES];\n  const E4_BITS = 1000000n;\n  const E4_EVENTS = 100000;')
sub('function resolveSite(definition, occurrence, written)', 'function resolveSite(definition, occurrence, written, profile)')
sub('if (!PRIMITIVES.includes(a)) refuse(name, "the primitives of edition 3 are add, sub and compare");','if (!(profile === "a4-pair" ? PRIMITIVES : OLD_PRIMITIVES).includes(a)) refuse(name, profile === "a4-pair" ? "unknown edition 4 primitive" : "the primitives of edition 3 are add, sub and compare");')
sub('function resolveProgram(raw, pool)', 'function resolveProgram(raw, pool, profile)')
sub('resolveSite(definition, occurrence, aList(form, `${name}.${occurrence}`))','resolveSite(definition, occurrence, aList(form, `${name}.${occurrence}`), profile)')
sub('const PROFILES = ["a3a-pair", "a3b-pair"];','const PROFILES = ["a3a-pair", "a3b-pair", "a4-pair"];')
sub('"${profile}" is not an edition 3 profile (a3a-pair or a3b-pair)','"${profile}" belongs to neither edition 3 nor edition 4 (use a3a-pair, a3b-pair or a4-pair)')
sub('resolveProgram(document.get("program"), pool)','resolveProgram(document.get("program"), pool, profile)')
sub('function quote(op, operands)', 'function quote(op, operands, remainingWork = null)')
# Inject only after old wrong-kind guard and before compare branch.
spot='    if (op === "compare") {\n      const parts = [sizes'
assert s.count(spot)==1
s=s.replace(spot,'''    // E4-b numerical rows. BigInt for every allowance, width and price.
    if (NEW_PRIMITIVES.includes(op)) {
      const l = b === 1n ? 0n : 1n << (b - 1n);
      let R, T, gamma, c = null, possible, measure;
      const set = (...xs) => ({ low: xs.reduce((u,v)=>u<v?u:v), high: xs.reduce(max), members: [...new Set(xs)] });
      const cap = (n) => { if (n > E4_BITS) throw new BrowserLimit("answer sizing exceeds the browser's 1,000,000-bit limit"); };
      const computed = (f,n) => () => { cap(n); return bits(f()); };
      if (op === "mul") {
        R=a+b; T=R+8n*p; gamma=a*b+2n*R;
        possible=a===1n||b===1n?set(1n,m):set(a+b-1n,a+b);
        measure=computed(()=>x.value*y.value, x.value===0n||y.value===0n?1n:R);
      } else if (op === "divmod") {
        if(y.value===0n){ R=3n; T=0n; gamma=1n; c=3n; }
        else if(a<b){ R=a+4n; T=8n*p; gamma=R; c=R; }
        else {
          const B=b+1n,K=max(1n,a-b+1n); R=a+4n; T=B+K+8n*p; gamma=B+K*(B+1n)+b+R;
          possible=b===1n?range(R,R):range(max(5n,a-b+4n),R);
          measure=()=>{cap(a);return 3n+bits(x.value/y.value)+bits(x.value%y.value);};
        }
      } else if(op==="shl") {
        if(x.value===0n){R=1n;T=4n*bits(2n*(R+2n));gamma=1n;c=1n;}
        else {
          if(remainingWork!==null && b>=bits(remainingWork)+2n) {
            return { parts: [], work: null, construction: null, possible: { symbolic: true,
              low: "2^"+(b-1n)+" + "+a, high:"2^"+b+" + "+a+" − 1" }, certified: true };
          }
          if(b>E4_BITS)throw new BrowserLimit("the exact quote exceeds the browser's 1,000,000-bit limit");
          const u=(1n<<b)-1n; R=a+u;T=4n*bits(2n*(R+2n));gamma=b+R;
          possible=range(a+l,a+u);measure=()=>a+y.value;
        }
      } else if(op==="shr") {
        const near=b<=bits(a);
        R=near?max(1n,a-l):1n;T=4n*bits(2n*(a+2n));gamma=near?b+R:1n;
        // Far has a header-sized result; near uses the exact width.
        possible=near?range(max(1n,a-((1n<<b)-1n)),max(1n,a-l)):range(1n,1n);
        measure=()=>near?max(1n,a-y.value):1n;
      } else {
        R=op==="and"?(a<b?a:b):m; T=4n*p; gamma=R+1n;
        if(op==="and")possible=a===b?set(a):range(1n,R);
        else if(op==="or"||a!==b)possible=set(m);
        else possible=range(1n,max(1n,a-1n));
        measure=computed(()=>op==="and"?x.value&y.value:op==="or"?x.value|y.value:x.value^y.value,m);
      }
      const parts=[sizes,["result reservation",R],["working space",T],["steps",gamma]];
      return price(parts,c,c===null?{possible,size:measure}:undefined);
    }
    if (op === "compare") {
      const parts = [sizes''')
# avoid giant l allocation across other ops; only compute l when required near or admitted shl price.
sub('const l = b === 1n ? 0n : 1n << (b - 1n);','const lower = () => b === 1n ? 0n : 1n << (b - 1n);')
sub('possible=range(a+l,a+u);','possible=range(a+lower(),a+u);')
sub('const near=b<=bits(a);\n        R=near?max(1n,a-l):1n;','const near=b<=bits(a), l=near?lower():0n;\n        R=near?max(1n,a-l):1n;')
sub('      if (!this.empty) {','''      // E4-c: standing zero exists even if not supplied in the catalogue.
      if (start.profile === "a4-pair") {
        this.zero = [...pool.entries.values()].find(e=>e.value.kind==="natural" && e.value.value===0n)?.value ?? natural(0n);
        this.names.set(this.zero, ["canonical", "natural-zero"]);
      }
      if (!this.empty) {''')
sub('      if (this.outcome) return null;\n      const { site, operands','''      if (this.outcome) return null;
      if (this.start.profile === "a4-pair" && this.events.length >= E4_EVENTS) {
        this.finish({ kind: "incomplete", cause: "Browser event limit (100,000 steps)" }); return null;
      }
      const { site, operands''')
sub('      const { work, construction: known, possible, size } = quote(site.op, operands);','''      let quoted;
      try { quoted = quote(site.op, operands, this.work); }
      catch (error) { if (!(error instanceof BrowserLimit)) throw error;
        return stop("incomplete", {kind:"incomplete",cause:error.message}); }
      const { work, construction: known, possible, size, certified } = quoted;
      if (this.start.profile === "a4-pair") { event.parts = quoted.parts; event.certified=!!certified; }
      if (certified) { event.price=[null,null];event.possible=possible;
        return stop("refused",{kind:"stop",axis:"work"}); }''')
sub('      const construction = known ?? size();','''      let construction;
      try { construction = known ?? size(); }
      catch (error) { if (!(error instanceof BrowserLimit)) throw error;
        return stop("incomplete", {kind:"incomplete",cause:error.message}); }''')
sub('      this.work -= work;\n      this.construction -= construction;','''      // Result length limit is after logical work/construction refusals and hold-stop,
      // but before committing or allocating a large result (E4-e).
      if(this.start.profile==="a4-pair" && NEW_PRIMITIVES.includes(site.op) &&
          construction>E4_BITS) return stop("incomplete",{kind:"incomplete",cause:"Browser result limit (1,000,000 cells)"});
      this.work -= work;
      this.construction -= construction;''')
sub('        case "compare": {\n          if (!numbers)', '''        case "mul": return numbers ? this.form(natural(x.value*y.value)) : plain(this.none);
        case "divmod": {
          if (!numbers) return plain(this.none);
          if (y.value===0n) return this.form(tuple([this.zero,x]));
          const q=this.form(natural(x.value/y.value)).value;
          const r=this.form(natural(x.value%y.value)).value;
          return this.form(tuple([q,r]));
        }
        case "shl": return numbers ? this.form(natural(x.value===0n?0n:x.value<<y.value)) : plain(this.none);
        case "shr": return numbers ? this.form(natural(y.value>=x.width?0n:x.value>>y.value)) : plain(this.none);
        case "and": return numbers ? this.form(natural(x.value&y.value)) : plain(this.none);
        case "or": return numbers ? this.form(natural(x.value|y.value)) : plain(this.none);
        case "xor": return numbers ? this.form(natural(x.value^y.value)) : plain(this.none);
        case "compare": {
          if (!numbers)''')
sub('      const frame = site.op === "entry" ? null : { kind: "call", site, activation, up: waiting };','''      // Last-place call has no intervening continuation; retain the opening call
      // frame, but the committed call always increments the logical activation.
      const tail = this.start.profile==="a4-pair" && site.op==="call" &&
        (waiting?.kind==="call" || (waiting===null && target===site.definition));
      const frame = site.op === "entry" ? null : tail ? waiting : { kind: "call", site, activation, up: waiting };''')
sub('return { DocumentError, decode, readStart, admit, quote, show, inOrder };','return { DocumentError, BrowserLimit, decode, readStart, admit, quote, show, inOrder };')
f.write_text(s)
