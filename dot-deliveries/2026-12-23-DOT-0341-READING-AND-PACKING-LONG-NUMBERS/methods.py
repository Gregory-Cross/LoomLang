from pathlib import Path
p=Path(__file__).resolve().parent
base=(p/'reference/ocaml/src/nat.ml').read_text()
# Original reference source including exact 0328 writer, followed by separately named alternatives.
unpack='''(* Canonical natural -> fresh little-endian bool array; zero has empty backing. *)
let to_binary_digits (x : t) =
  if Array.length x = 0 then [||]
  else Array.init (width_count x) (fun i ->
    ((x.(i / base_bits) lsr (i mod base_bits)) land 1) <> 0)
'''
pack='''(* Fresh normalized limbs from little-endian binary digits; input never changed. *)
let of_binary_digits bits =
  let n = Array.length bits in
  let l = if n = 0 then 0 else 1 + (n - 1) / base_bits in
  let r = Array.make l 0 in
  for i = 0 to n - 1 do
    if bits.(i) then begin
      let j = i / base_bits in
      r.(j) <- r.(j) lor (1 lsl (i mod base_bits))
    end
  done;
  normalize r
'''
r0='''let read_old bits_text =
  let n = String.length bits_text in
  if n = 0 || (n > 1 && bits_text.[0] = '0') || not (String.for_all is_digit bits_text)
  then invalid_arg "Core.value: expected canonical decimal";
  if bits_text = "0" then [||] else
    let quotient = Bytes.of_string bits_text in
    let first = ref 0 and bits_reversed = ref [] in
    while !first < n do
      let remainder = ref 0 in
      for i = !first to n - 1 do
        let d = 10 * !remainder + Char.code (Bytes.get quotient i) - 48 in
        Bytes.set quotient i (Char.chr (48 + d / 2));
        remainder := d mod 2
      done;
      bits_reversed := (!remainder = 1) :: !bits_reversed;
      if Bytes.get quotient !first = '0' then incr first
    done;
    Array.of_list (List.rev !bits_reversed)
'''
old_dec=base[base.index('let decode_decimal s ='):base.index('let of_decimal s =')]
assert 'Ok !acc' in old_dec
# In-place variant preserves exact lexical fault priority and old <=36 chars branch.
new_dec=old_dec.replace('let decode_decimal s =','let decode_decimal_buffer s =',1)
marker='''    else begin
      let acc = ref zero and i = ref 0 in'''
assert marker in new_dec
new_dec=new_dec.replace(marker,'''    else if n <= 36 then begin
      let acc = ref zero and i = ref 0 in''',1)
suf='''      Ok !acc
    end

'''
assert new_dec.endswith(suf)
new_dec=new_dec[:-len(suf)]+'''      Ok !acc
    end else begin
      (* A decimal chunk is < 10^9 < base, so each advances by at most one limb. *)
      let acc = Array.make (1 + (n - 1) / 9) 0 in
      let used = ref 0 and i = ref 0 in
      while !i < n do
        let k = Stdlib.min 9 (n - !i) in
        let chunk = ref 0 in
        for j = !i to !i + k - 1 do chunk := (!chunk * 10) + (Char.code s.[j] - 48) done;
        let carry = ref !chunk in
        let m = pow10.(k) in
        for j = 0 to !used - 1 do
          let v = acc.(j) * m + !carry in
          acc.(j) <- v land mask;
          carry := v lsr base_bits
        done;
        if !carry <> 0 then begin
          acc.(!used) <- !carry;
          incr used
        end;
        i := !i + k
      done;
      Ok (if !used = Array.length acc then acc else Array.sub acc 0 !used)
    end

'''
readers='''let read_via decoder s =
  (* The outer Core validation is kept in every production reader. *)
  let n = String.length s in
  if n = 0 || (n > 1 && s.[0] = '0') || not (String.for_all is_digit s)
  then invalid_arg "Core.value: expected canonical decimal";
  if s = "0" then [||] else
    match decoder s with Ok x -> to_binary_digits x | Error _ -> invalid_arg "Core.value: expected canonical decimal"
let read_alloc = read_via decode_decimal
let read_buffer = read_via decode_decimal_buffer
'''
p01='''let pack_old bits =
  let n = ref zero in
  for i = Array.length bits - 1 downto 0 do
    let doubled = add !n !n in
    n := if bits.(i) then add doubled one else doubled
  done;
  !n

let pack_groups bits =
  let acc = ref zero and hi = ref (Array.length bits) in
  while !hi > 0 do
    let k = Stdlib.min 29 !hi in
    let chunk = ref 0 in
    for i = !hi - 1 downto !hi - k do
      chunk := (!chunk lsl 1) lor (if bits.(i) then 1 else 0)
    done;
    acc := mul_add_small !acc (1 lsl k) !chunk;
    hi := !hi - k
  done;
  !acc
'''
(p/'methods.ml').write_text(base+'\n'+unpack+'\n'+pack+'\n'+r0+'\n'+new_dec+'\n'+readers+'\n'+p01)
(p/'unpack-method.txt').write_text(unpack)
(p/'pack-method.txt').write_text(pack)
(p/'decode-buffer-method.txt').write_text(new_dec)
