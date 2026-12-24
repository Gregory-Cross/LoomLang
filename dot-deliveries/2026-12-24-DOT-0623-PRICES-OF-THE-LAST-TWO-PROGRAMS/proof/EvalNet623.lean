import NetPrice623
open LoomE4 LoomE4.Network
def cs (n:Nat):List Cmp := (List.range n).flatMap fun i=>(List.range i).reverse.map (fun j=>(j,j+1))
#eval rawPrice (question 0 [])
#eval rawPrice (question 1 [])
#eval rawPrice (question 2 [(0,1)])
#eval rawPrice (question 3 [(0,1),(1,2),(0,1)])
#eval rawExact (.nat 3)
#eval rawExact (question 2 [(1,0)])
#eval rawExact (question 2 [])
