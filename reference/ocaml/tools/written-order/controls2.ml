let bad () = invalid_arg "x"
let say () = prerr_endline "x"
let cell = ref 0
let tick () = incr cell; !cell
let add x y = x + y
type pair = Pair of int * int
type fields = {a:int; b:int}
let a () = bad (), bad () (* refuse tuple *)
let b () = Pair (tick (), tick ()) (* refuse constructor *)
let c () = add (tick ()) (bad ()) (* refuse apply *)
let d () = let x=tick () and y=tick () in x+y (* refuse let-and *)
let e () = match tick (), tick () with x,y -> x+y (* refuse match-tuple *)
let f () = {a=tick (); b=tick ()} (* refuse record *)
let g () = [tick (); tick ()] (* refuse cons *)
let h () = [|tick (); tick ()|] (* refuse array *)
let i () = !cell, tick () (* refuse tuple *)
let j () = say (), bad () (* refuse tuple *)
let k fn = fn (), bad () (* refuse tuple *)
let l () = let x=tick () in let y=tick () in x,y (* pass *)
let m () = 1, bad () (* pass *)
let n () = (fun () -> tick ()),(fun () -> tick ()) (* pass *)
let o () = (tick ()=0) && (tick ()=1) (* pass *)
let p () = !cell, !cell (* pass *)
let q () = List.length [1], List.rev [2] (* pass *)
let s () = (tick ()=0) || (tick ()=1) (* pass *)
let t () = (prerr_endline "a"; prerr_endline "b") (* pass *)
let u () = List.map (fun x -> tick ()+x) [1], bad () (* refuse tuple *)
let v () = (let () = say () in add) (bad ()) 0 (* refuse apply *)

module Nat = struct let add a b = print_endline "first"; a + b end
let witness () = (Nat.add 1 2, print_endline "second") (* refuse tuple *)
module Stdlib = struct module List = struct let length _ = prerr_endline "effect"; 0 end end
let collision () = Stdlib.List.length [], bad () (* refuse tuple *)
