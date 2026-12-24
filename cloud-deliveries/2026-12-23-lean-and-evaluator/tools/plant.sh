S=$1; n=$2; t=$S/pl/$n; mkdir -p $S/pl; rm -rf $t; cp -r $S/tr/e5 $t; python3 - $t/reference/ocaml/src $n <<'P'
import sys; d,n=sys.argv[1:]
K="(if a.strict_stop then [] else before.ledger.reversed_entries)"
F={"02":("core.ml",K,"[]"),"03":("core.ml",K,"(match before.ledger.reversed_entries with _ :: t when a.strict_stop && Hashtbl.hash (Nat.to_decimal next_w) mod 10 <> 0 -> t | l -> l)"),
"07":("json.ml","String.equal k name","String.(equal (lowercase_ascii k) (lowercase_ascii name))"),
"11":("program.ml","By_name.of_seq (List.to_seq sites)","By_name.of_seq (Seq.take 1024 (List.to_seq sites))"),
"13":("program.ml",'if tuple_name <> "" && rows tuple_name = [] then','if tuple_name <> "" && not (e3 tuple_name) then'),
"16":("program.ml","By_name.find_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1)","(match By_name.find_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1) with None -> Some (snd (By_name.min_binding _loom_ord4_59029_1)) | x -> x)"),
"17":("nat.ml","((high lsl base_bits) lor low)","((high lsl base_bits) + low land (-2) + low land 1)")}
f,a,b=F[n]; p=d+"/"+f; s=open(p,encoding="utf-8").read(); assert s.count(a)==1,(n,s.count(a)); open(p,"w",encoding="utf-8").write(s.replace(a,b))
P
python3 -B $S/w/bld.py $t $S/im/p$n regular loose; rm -rf $t
