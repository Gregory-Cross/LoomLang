import Proved04
namespace LoomE4.First04
-- Shortening the statement to naturals only misses a mixed tuple and wrong input kind.
example : answer (.tuple [.nat 2,.tuple [],.nat 3])=.none := rfl
example : answer (.nat 5)=.none := rfl
-- Omitting any field, e.g. first position, cannot support all-input sum.
example : answer (.tuple [.nat 2,.nat 3])≠answer (.tuple [.nat 3]) := by intro h; change Value.nat 5 = Value.nat 3 at h; injection h; omega
example : answer (.tuple [])=.nat 0 := rfl
example : answer (.tuple [.nat 2,.nat 3,.nat 2])=.nat 7 := rfl
end LoomE4.First04
