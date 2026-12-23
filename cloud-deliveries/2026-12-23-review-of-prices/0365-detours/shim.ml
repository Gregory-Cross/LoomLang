module List = struct include List
 let find_index p l = let rec go i = function [] -> None | x::r -> if p x then Some i else go (i+1) r in go 0 l
 let find_mapi f l = let rec go i = function [] -> None | x::r -> (match f i x with Some _ as s -> s | None -> go (i+1) r) in go 0 l
 let filter_mapi f l = List.filter_map (fun x->x) (List.mapi f l)
 let is_empty l = l = []
end
