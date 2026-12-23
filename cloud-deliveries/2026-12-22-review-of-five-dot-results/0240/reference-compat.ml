module List = struct include List
 let find_index p l = let rec g i = function [] -> None | x::r -> if p x then Some i else g (i+1) r in g 0 l
 let find_mapi f l = let rec g i = function [] -> None | x::r -> (match f i x with Some y -> Some y | None -> g (i+1) r) in g 0 l
 let filter_mapi f l = List.filter_map (fun x->x) (List.mapi f l)
 let is_empty l = l = []
 let rec take n = function x::r when n>0 -> x::take (n-1) r | _ -> []
 let rec drop n = function _::r when n>0 -> drop (n-1) r | l -> l
end
