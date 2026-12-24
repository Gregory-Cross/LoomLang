import SourcePath
namespace LoomE3.ShelfPrime
set_option maxRecDepth 20000
theorem rows_done0 (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (hi:i=len) (ha : acc < lim) :
    ∃ cost, Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] rowsBody (.case ⟨"truth",2⟩ 0 (.tuple [])) cost := by
  have h_s2 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 0]) (.nat i) _ := computes_loc rfl
  have h_s3 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 1]) (.nat len) _ := computes_loc rfl
  have h_s1 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0]) (orderOf i len) _ := computes_compare h_s2 h_s3
  rw [show orderOf i len = (.case ⟨"order",3⟩ 1 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ i < len by omega, show i = len by omega]] at h_s1
  have h_s171 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 0]) (.nat acc) _ := computes_loc rfl
  have h_s172 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 1]) (.nat lim) _ := computes_loc rfl
  have h_s170 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0]) (orderOf acc lim) _ := computes_compare h_s171 h_s172
  rw [show orderOf acc lim = (.case ⟨"order",3⟩ 0 (.tuple [])) from by simp [orderOf,order,Value.empty,show acc < lim by omega]] at h_s170
  have h_s173 : Computes program [(.tuple []), (.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 1]) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_lit
  have h_s169 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2]) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_caseOf h_s170 (by rfl) h_s173
  have h_s0 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody []) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_caseOf h_s1 (by rfl) h_s169
  exact ⟨_, h_s0⟩
#print axioms rows_done0

theorem rows_done1 (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (hi:i=len) (ha : acc = lim) :
    ∃ cost, Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] rowsBody (.case ⟨"truth",2⟩ 1 (.tuple [])) cost := by
  have h_s2 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 0]) (.nat i) _ := computes_loc rfl
  have h_s3 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 1]) (.nat len) _ := computes_loc rfl
  have h_s1 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0]) (orderOf i len) _ := computes_compare h_s2 h_s3
  rw [show orderOf i len = (.case ⟨"order",3⟩ 1 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ i < len by omega, show i = len by omega]] at h_s1
  have h_s171 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 0]) (.nat acc) _ := computes_loc rfl
  have h_s172 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 1]) (.nat lim) _ := computes_loc rfl
  have h_s170 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0]) (orderOf acc lim) _ := computes_compare h_s171 h_s172
  rw [show orderOf acc lim = (.case ⟨"order",3⟩ 1 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ acc < lim by omega, show acc = lim by omega]] at h_s170
  have h_s174 : Computes program [(.tuple []), (.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 2]) (.case ⟨"truth",2⟩ 1 (.tuple [])) _ := computes_lit
  have h_s169 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2]) (.case ⟨"truth",2⟩ 1 (.tuple [])) _ := computes_caseOf h_s170 (by rfl) h_s174
  have h_s0 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody []) (.case ⟨"truth",2⟩ 1 (.tuple [])) _ := computes_caseOf h_s1 (by rfl) h_s169
  exact ⟨_, h_s0⟩
#print axioms rows_done1

theorem rows_done2 (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (hi:i=len) (ha : acc > lim) :
    ∃ cost, Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] rowsBody (.case ⟨"truth",2⟩ 0 (.tuple [])) cost := by
  have h_s2 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 0]) (.nat i) _ := computes_loc rfl
  have h_s3 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 1]) (.nat len) _ := computes_loc rfl
  have h_s1 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0]) (orderOf i len) _ := computes_compare h_s2 h_s3
  rw [show orderOf i len = (.case ⟨"order",3⟩ 1 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ i < len by omega, show i = len by omega]] at h_s1
  have h_s171 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 0]) (.nat acc) _ := computes_loc rfl
  have h_s172 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0, 1]) (.nat lim) _ := computes_loc rfl
  have h_s170 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 0]) (orderOf acc lim) _ := computes_compare h_s171 h_s172
  rw [show orderOf acc lim = (.case ⟨"order",3⟩ 2 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ acc < lim by omega, show acc ≠ lim by omega]] at h_s170
  have h_s175 : Computes program [(.tuple []), (.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2, 3]) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_lit
  have h_s169 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [2]) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_caseOf h_s170 (by rfl) h_s175
  have h_s0 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody []) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_caseOf h_s1 (by rfl) h_s169
  exact ⟨_, h_s0⟩
#print axioms rows_done2

theorem rows_past (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (hi:len<i) :
    ∃ cost, Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] rowsBody (.case ⟨"truth",2⟩ 0 (.tuple [])) cost := by
  have h_s2 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 0]) (.nat i) _ := computes_loc rfl
  have h_s3 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0, 1]) (.nat len) _ := computes_loc rfl
  have h_s1 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [0]) (orderOf i len) _ := computes_compare h_s2 h_s3
  rw [show orderOf i len = (.case ⟨"order",3⟩ 2 (.tuple [])) from by simp [orderOf,order,Value.empty,show ¬ i < len by omega, show i ≠ len by omega]] at h_s1
  have h_s176 : Computes program [(.tuple []), (.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody [3]) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_lit
  have h_s0 : Computes program [(.nat n), (.nat lim), (.nat g), (.tuple fs), (.nat i), (.nat prev), (.nat acc), (.nat len)] (sourceAt rowsBody []) (.case ⟨"truth",2⟩ 0 (.tuple [])) _ := computes_caseOf h_s1 (by rfl) h_s176
  exact ⟨_, h_s0⟩
#print axioms rows_past

end LoomE3.ShelfPrime
