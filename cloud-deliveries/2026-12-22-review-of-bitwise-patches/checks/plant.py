"""plant.py BUILD POPDIR SCRATCH PART/PARTS [WORD]: plants one fault at a time in the staged program.ml of BUILD (patches 1 and 2 with names by number), builds, and
counts for each population the runs whose exit or record differ from BUILD's. BUILD itself equals e4.mjs on kept and random, the blind reader's
evaluator on blind, and the unpatched evaluator (with the same names) on old and names. FULL=1: whole populations, not samples. POPS=a,b: only these."""
import os,subprocess,sys,shutil,pathlib
F=[
('and: left digit above b not read','let left = if index < a then read "column" 1 index else 0 in','let left = if index < a && (op <> And || index < b) then read "column" 1 index else 0 in'),
('digitwise: size pass ends at the first column','let rec top index = if digit read index = 1 || index = 0 then index + 1 else top (index - 1) in','let rec top index = if digit read index = 1 || index = 1 then index + 1 else if index = 0 then 1 else top (index - 1) in'),
('or: a digit above the narrower operand is lost','let right = if index < b then read "column" 2 index else 0 in','let right = if index < b then (let d = read "column" 2 index in if index < 64 then d else 0) else 0 in'),
('shr: digits kept in the old place','keep (index - shift) (read "copy" 1 index)','keep index (read "copy" 1 index)'),
('shr: width one less when all digits but one go','Nat.of_int (max 1 (a - shift)),','Nat.of_int (max 1 (if shift = a - 2 then 1 else a - shift)),'),
('shl: zero test looks at the amount','read "zero-test" 1 0 = 0','read "zero-test" 2 0 = 0'),
('amount: the highest digit read twice','down (b - 1) Nat.zero','(ignore (read "amount" 2 (b - 1)); down (b - 1) Nat.zero)'),
('shr: amount taken modulo 1024','let shift = small (amount b read) in','let shift = small (amount b read) land 1023 in'),
('ranges: a gap is accepted','| Some _ -> failwith "Program: the digits of a pass are no range"','| Some r -> r.last <- index'),
('ranges: reference of the other operand','(fun position -> if position = 1 then left else right) in\n      ranges := []; "digit_ranges",shown in','(fun position -> if position = 2 then left else right) in\n      ranges := []; "digit_ranges",shown in'),
('D: a set keeps equal members','Set (List.sort_uniq Nat.compare (List.map','Set (List.sort Nat.compare (List.map'),
('D: upper end of an interval keeps its value','| Interval (low, high) -> Interval (short available low, short available high)','| Interval (low, high) -> Interval (short available low, high)'),
('D: C not added to minus','then Power { minus; plus; power } else Number Nat.zero','then Power { minus = Nat.sub_trunc minus available; plus; power } else Number Nat.zero'),
('D: expression written as a number when C has as many digits','if Nat.compare (Nat.of_int power) (Nat.bits minus) >= 0\n         || Nat.compare','if Nat.compare'),
('an expression whose image is 0 only if minus is small','|| Nat.compare (Nat.add (two_to power) plus) minus > 0','|| (Nat.compare minus (Nat.of_int 40) < 0 && Nat.compare (Nat.add (two_to power) plus) minus > 0)'),
('sole: an interval has no sole number','| Interval (Number low, Number high) -> equal low high','| Interval (Number low, Number high) -> ignore (equal low high); None'),
('greatest number of a point and interval is the point','| Interval (_, high) | Point_interval (_, _, high) -> high','| Interval (_, high) -> high | Point_interval (point, _, _) -> Number point'),
('certificate decided by the construction left','let quote = Bits.quote op left_width right_width available_work in|Bits.quote op left_width right_width available_work','Bits.quote op left_width right_width (Nat.add available_work (if Nat.equal available_construction Nat.zero then Nat.one else Nat.zero))'),
('certificate: available shows C','["work_certificate",obj ["available",Json.Num available_work;','["work_certificate",obj ["available",Json.Num available_construction;'),
('certified: deficits have w-W = 0','| None -> cut_for_work None true','| None -> cut_for_work (Some Nat.zero) true'),
('symbolic deficit: operands exchanged','"operands",Json.Arr [reference_json left;reference_json right];\n             "price_row",str price_row','"operands",Json.Arr [reference_json right;reference_json left];\n             "price_row",str price_row'),
('shr far: R of the far row 2','let r = if wide then 1 else max 1 (a - least) in','let r = if wide then min 2 a else max 1 (a - least) in'),
('far row checks construction before work hold','if not from_headers then\n','if not from_headers && not (Nat.equal available_construction Nat.zero) then\n'),
('stored width of a shifted number is that of its operand','contribution = Some width; empty = false; payload = Some value };\n        reference in','contribution = Some (match row with `Bits (Shl|Shr) -> left_width | _ -> width); empty = false; payload = Some value };\n        reference in'),
('stored number of xor is the left operand','let value = Core.of_b8_bits cells in','let value = if row = `Bits Xor && width = left_width then left_digits else Core.of_b8_bits cells in'),
('one operand of a bitwise operation stays held','if mixed then stage_action (Make (reference,[||],2));','if mixed then stage_action (Make (reference,[||],(match row with `Bits _ -> 1 | _ -> 2)));'),
('a stop at commit of a new operation is overlooked','let stopped = paid_stop paid q in\n      fragment "Commit" ["debit"','let stopped = (match row with `Bits _ | `Mul -> None | _ -> paid_stop paid q) in\n      fragment "Commit" ["debit"'),
('visit of a new operation not counted','    Hashtbl.replace visits site visit;\n    before_quote ~definition ~occurrence ~kind:operation','    (match row with `Bits _ -> () | _ -> Hashtbl.replace visits site visit);\n    before_quote ~definition ~occurrence ~kind:operation'),
('add and sub: no route at a stop under the hold','`Add | `Sub -> Some route |','`Add | `Sub -> None |'),
('old profiles: ranges for all','let e4 = function "a4-pair" -> true | _ -> false','let e4 = function "a4-pair" | "a3a-pair" -> true | _ -> false'),
('the name xor allowed in edition 3','| "xor" when e4_mode ->','| "xor" when e3_mode ->'),
('the name mul allowed in edition 3','| "mul" when e4_mode ->','| "mul" when e3_mode ->'),
('analysis visits: no counter under a4','let analysis_counts = if e3_rules s.profile then','let analysis_counts = if s.profile="a3b-pair" then'),
('a producer cell can be filled only once under a4','(not (e3_rules s.profile) && Option.is_some cells.(pos))','(s.profile <> "a3b-pair" && Option.is_some cells.(pos))'),
('mul: columns from one too low','for left = max 0 (column - b + 1) to','for left = max 0 (column - b + 2) to'),
('mul: S one too low','else [n (a + b - 1); r]','else [n (a + b - 2); r]'),
('mul: size pass one column short','columns a b (a + b) read (fun column digit','columns a b (a + b - 1) read (fun column digit'),
('divmod: highest place of the buffer ignored','let relation = ref buffer.(b) in\n      for place','let relation = ref 0 in\n      for place'),
('divmod: remainder 0 has width 0','if !rwidth=0 && (buffer.(place)=1 || place=0) then','if !rwidth=0 && buffer.(place)=1 then'),
('divmod: K one less in the record','(("K",i k))|"K",i k','"K",i (k-1)'),
('divmod short: remainder read upwards','for j=x-1 downto 0 do remainder.(j) <- digit "Stage" 1 j "remainder-emission"=1 done','for j=0 to x-1 do remainder.(j) <- digit "Stage" 1 j "remainder-emission"=1 done'),
('divmod: zero mark of the dividend','lazy (B8.is_zero (digits numbers right))','lazy (B8.is_zero (digits numbers left))'),
('n/0: digits of the standing zero not kept','numbers.formed_digits <- References.add Canonical_zero zero numbers.formed_digits;','ignore zero; ignore numbers;'),
('n/0: standing zero stored anew each time','if mixed && not (Values.holds (private_root ()).store Canonical_zero) then','if mixed then'),
('divmod: pair holds one part only','?edges:(if mixed then Some [|0;0|] else None)','?edges:(if mixed then Some [|0|] else None)'),
('divmod: S of a refusal starts at 4','Widths.Interval (bound 5, bound plan.bound)','Widths.Interval (bound 4, bound plan.bound)'),
('divmod.funded: a stop at hold is not prepared','let ready = match plan.construction with None when mixed -> prepare c | _ -> early in','let ready = early in'),
('build limit answered as a refusal of the document','| _ -> raise (Storage "a number wider than this build can hold")','| _ -> bad "too wide"'),
]
def load(p):
    r={}
    for l in p.splitlines(): c=l.split('\t'); r[c[0]]=(c[1],c[2])
    return r
if __name__=='__main__':
    build,pop,scratch=map(os.path.abspath,sys.argv[1:4]); part,parts=map(int,sys.argv[4].split('/')); word=sys.argv[5] if len(sys.argv)>5 else ''
    here=os.path.dirname(os.path.abspath(__file__)); text=open(build+'/program.ml',encoding='utf-8').read(); full=os.environ.get('FULL')
    P=[('old',here+'/old.in',5),('names',here+'/names.in',23),('kept',pop+'/kept.in',1),('random',pop+'/random.in',7),('blind',pop+'/blind.in',4),('corners',pop+'/corners.in',1)]
    if os.environ.get('POPS'): P=[p for p in P if p[0] in os.environ['POPS'].split(',')]
    env=dict(os.environ,HASH='1')
    def ask(ref,file,n): return subprocess.run([here+'/batch',ref,'0',str(1 if full else n),'2'],stdin=open(file),capture_output=True,text=True,env=env).stdout
    base={}
    for i,(name,old,new) in enumerate([('none (control)','','')]+F):
        if i%parts!=part and i or word not in name: continue
        if i:
            olds=old.split('|') if text.count(old)==0 else [old]; hit=[o for o in olds if text.count(o)==1]
            if not hit: print(f'{name}\tNOT PLANTED {[text.count(o) for o in olds]}',flush=True); continue
            t=text.replace(hit[0],new)
        else: t=text
        d=f'{scratch}/{part}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); open(d+'.ml','w',encoding='utf-8').write(t)
        c=subprocess.run([here+'/mk.sh',build,d+'.ml',d],capture_output=True,text=True)
        if c.returncode: print(f'{name}\tDOES NOT BUILD {c.stderr[-200:]!r}',flush=True); continue
        row=[]
        for p,f,n in P:
            if p not in base: base[p]=load(ask(build+'/ref',f,n))
            got=load(ask(d+'/ref',f,n)); w=base[p]; row.append(f"{p} {sum(got[k]!=w[k] and 'T' not in(got[k][0],w[k][0]) or (got[k][0]=='T')!=(w[k][0]=='T') for k in w)}/{len(w)}")
        print(name+'\t'+'\t'.join(row),flush=True)
