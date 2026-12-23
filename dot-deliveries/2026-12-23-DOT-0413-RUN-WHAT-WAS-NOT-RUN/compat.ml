module List = struct
  include Stdlib.List
  let find_index f xs =
    let rec loop i = function [] -> None | x::rest -> if f x then Some i else loop (i+1) rest in loop 0 xs
  let filter_mapi f xs =
    let rec loop i acc = function [] -> rev acc | x::rest ->
      loop (i+1) (match f i x with None -> acc | Some y -> y::acc) rest in loop 0 [] xs
end
