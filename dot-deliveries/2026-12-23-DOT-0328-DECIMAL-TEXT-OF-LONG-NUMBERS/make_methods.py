from pathlib import Path
import difflib
p=Path('q0328'); old=(p/'work/reference/ocaml/src/nat.ml').read_text()
start=old.index('let to_decimal (x : t) =')
base_body=old[start:]
assert base_body.endswith('  end\n')
marker='    let b = Buffer.create (9 * List.length !chunks) in'
offset=base_body.index(marker)
format_tail=base_body[offset:]
initial=base_body[:offset]
inplace='''    let chunks = ref [] in
    if Array.length x <= 4 then begin
      let cur = ref x in
      while Array.length !cur > 0 do
        let q, r = divmod_small !cur 1_000_000_000 in
        chunks := r :: !chunks;
        cur := q
      done
    end else begin
      (* The original number is immutable. Divide only its private copy.
         The active prefix is the quotient in base 2^30; each pass leaves
         one base-10^9 remainder. v < 10^9 * 2^30 < 2^60. *)
      let cur = Array.copy x in
      let n = ref (Array.length cur) in
      while !n > 0 do
        let rem = ref 0 in
        for i = !n - 1 downto 0 do
          let v = (!rem lsl base_bits) lor cur.(i) in
          let q = v / 1_000_000_000 in
          cur.(i) <- q;
          rem := v - (q * 1_000_000_000)
        done;
        chunks := !rem :: !chunks;
        while !n > 0 && cur.(!n - 1) = 0 do decr n done
      done
    end;
'''
horner='''    let chunks = ref [] in
    if Array.length x <= 4 then begin
      let cur = ref x in
      while Array.length !cur > 0 do
        let q, r = divmod_small !cur 1_000_000_000 in
        chunks := r :: !chunks;
        cur := q
      done
    end else begin
      (* Each binary limb contributes less than two decimal chunks. *)
      let digits = Array.make (2 * Array.length x) 0 in
      let used = ref 0 in
      for i = Array.length x - 1 downto 0 do
        let carry = ref x.(i) in
        for j = 0 to !used - 1 do
          let v = (digits.(j) lsl base_bits) + !carry in
          let q = v / 1_000_000_000 in
          digits.(j) <- v - (q * 1_000_000_000);
          carry := q
        done;
        while !carry > 0 do
          let q = !carry / 1_000_000_000 in
          digits.(!used) <- !carry - (q * 1_000_000_000);
          incr used;
          carry := q
        done
      done;
      for j = 0 to !used - 1 do chunks := digits.(j) :: !chunks done
    end;
'''
header=base_body[:base_body.index('    let chunks')]
assert header.endswith('  else begin\n')
for label,body in [('inplace',inplace),('horner',horner)]:
 new=old[:start]+header+body+format_tail
 (p/f'work/{label}.ml').write_text(new)
 (p/f'delivery/{label}.candidate.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/reference/ocaml/src/nat.ml','b/reference/ocaml/src/nat.ml')))
# Exact baseline source plus candidates as additional functions, no interface in microbench.
(p/'work/methods.ml').write_text(old+'\n'+header.replace('to_decimal','to_decimal_inplace')+inplace+format_tail+'\n'+header.replace('to_decimal','to_decimal_horner')+horner+format_tail)
