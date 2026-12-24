import NetPrice623
open LoomE4 LoomE4.Network
def cs (n:Nat):List Cmp := (List.range n).flatMap fun i=>(List.range i).reverse.map (fun j=>(j,j+1))
#eval rawPrice (question 17 (cs 17))
