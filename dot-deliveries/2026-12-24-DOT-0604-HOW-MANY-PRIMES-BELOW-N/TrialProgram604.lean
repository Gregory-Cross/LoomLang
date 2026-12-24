import Read596
namespace LoomE4.Trial604
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def rules_eqResult:List Rule := [⟨[(.con0 ⟨"order",3⟩ 1)],(.lit ⟨"eqResult","yes"⟩ (.nat 1))⟩,⟨[.var],(.lit ⟨"eqResult","no"⟩ (.nat 0))⟩]
def def_eqResult:Def := ⟨"eqResult",1,.ruled rules_eqResult⟩
def rules_ltResult:List Rule := [⟨[(.con0 ⟨"order",3⟩ 0)],(.lit ⟨"ltResult","yes"⟩ (.nat 1))⟩,⟨[.var],(.lit ⟨"ltResult","no"⟩ (.nat 0))⟩]
def def_ltResult:Def := ⟨"ltResult",1,.ruled rules_ltResult⟩
def body_eq:Expr := (.call ⟨"eq","s0"⟩ 0 [(.prim ⟨"eq","s1"⟩ .compare (.loc ⟨"eq","s2"⟩ 0) (.loc ⟨"eq","s3"⟩ 1))])
def def_eq:Def := ⟨"eq",2,.plain body_eq⟩
def body_lt:Expr := (.call ⟨"lt","s0"⟩ 1 [(.prim ⟨"lt","s1"⟩ .compare (.loc ⟨"lt","s2"⟩ 0) (.loc ⟨"lt","s3"⟩ 1))])
def def_lt:Def := ⟨"lt",2,.plain body_lt⟩
def body_prime:Expr := (.caseOf ⟨"prime","s0"⟩ (.prim ⟨"prime","s1"⟩ .compare (.call ⟨"prime","s2"⟩ 3 [(.loc ⟨"prime","s3"⟩ 0), (.prim ⟨"prime","s4"⟩ .mul (.loc ⟨"prime","s5"⟩ 1) (.loc ⟨"prime","s6"⟩ 1))]) (.lit ⟨"prime","s7"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.lit ⟨"prime","s8"⟩ (.nat 1)))] (some (.caseOf ⟨"prime","s9"⟩ (.prim ⟨"prime","s10"⟩ .compare (.call ⟨"prime","s11"⟩ 2 [(.get ⟨"prime","s12"⟩ (.prim ⟨"prime","s13"⟩ .divmod (.loc ⟨"prime","s14"⟩ 0) (.loc ⟨"prime","s15"⟩ 1)) (.lit ⟨"prime","s16"⟩ (.nat 1))), (.lit ⟨"prime","s17"⟩ (.nat 0))]) (.lit ⟨"prime","s18"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.lit ⟨"prime","s19"⟩ (.nat 0)))] (some (.call ⟨"prime","s20"⟩ 4 [(.loc ⟨"prime","s21"⟩ 0), (.prim ⟨"prime","s22"⟩ .add (.loc ⟨"prime","s23"⟩ 1) (.lit ⟨"prime","s24"⟩ (.nat 1)))])))))
def def_prime:Def := ⟨"prime",2,.plain body_prime⟩
def body_count:Expr := (.caseOf ⟨"count","s0"⟩ (.prim ⟨"count","s1"⟩ .compare (.call ⟨"count","s2"⟩ 3 [(.loc ⟨"count","s3"⟩ 1), (.loc ⟨"count","s4"⟩ 0)]) (.lit ⟨"count","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.call ⟨"count","s6"⟩ 5 [(.loc ⟨"count","s7"⟩ 1), (.prim ⟨"count","s8"⟩ .add (.loc ⟨"count","s9"⟩ 2) (.lit ⟨"count","s10"⟩ (.nat 1))), (.prim ⟨"count","s11"⟩ .add (.loc ⟨"count","s12"⟩ 3) (.call ⟨"count","s13"⟩ 4 [(.loc ⟨"count","s14"⟩ 2), (.lit ⟨"count","s15"⟩ (.nat 2))]))]))] (some (.loc ⟨"count","s16"⟩ 2)))
def def_count:Def := ⟨"count",3,.plain body_count⟩
def body_check:Expr := (.caseOf ⟨"check","s0"⟩ (.prim ⟨"check","s1"⟩ .compare (.call ⟨"check","s2"⟩ 2 [(.loc ⟨"check","s3"⟩ 0), (.loc ⟨"check","s4"⟩ 0)]) (.lit ⟨"check","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.call ⟨"check","s6"⟩ 5 [(.loc ⟨"check","s7"⟩ 1), (.lit ⟨"check","s8"⟩ (.nat 2)), (.lit ⟨"check","s9"⟩ (.nat 0))]))] (some (.lit ⟨"check","s10"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))))
def def_check:Def := ⟨"check",1,.plain body_check⟩
def program:Program := ⟨[],[def_eqResult,def_ltResult,def_eq,def_lt,def_prime,def_count,def_check],6⟩
theorem val_eqResult (vs:List Value):program.value 0 vs=(firstMatch rules_eqResult vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_eqResult) rfl rfl
theorem val_ltResult (vs:List Value):program.value 1 vs=(firstMatch rules_ltResult vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_ltResult) rfl rfl
theorem val_eq (vs:List Value):program.value 2 vs=ev program.value vs body_eq := value_plain (d:=def_eq) rfl rfl
theorem val_lt (vs:List Value):program.value 3 vs=ev program.value vs body_lt := value_plain (d:=def_lt) rfl rfl
theorem val_prime (vs:List Value):program.value 4 vs=ev program.value vs body_prime := value_plain (d:=def_prime) rfl rfl
theorem val_count (vs:List Value):program.value 5 vs=ev program.value vs body_count := value_plain (d:=def_count) rfl rfl
theorem val_check (vs:List Value):program.value 6 vs=ev program.value vs body_check := value_plain (d:=def_check) rfl rfl
def onOrder (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if 1=j then a p else b else some .none | _=>some .none
noncomputable def frame_eq (v0 v1:Value):Option Value := (((some v0).bind fun as1 => (some v1).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun as0_0=>(some []).bind fun zs0_0=>some (as0_0::zs0_0)).bind (program.value 0)
theorem sem_eq (v0 v1:Value):program.value 2 [v0,v1]=frame_eq v0 v1 := by
  rw [val_eq,body_eq,frame_eq]
  rfl
noncomputable def frame_lt (v0 v1:Value):Option Value := (((some v0).bind fun as1 => (some v1).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun as0_0=>(some []).bind fun zs0_0=>some (as0_0::zs0_0)).bind (program.value 1)
theorem sem_lt (v0 v1:Value):program.value 3 [v0,v1]=frame_lt v0 v1 := by
  rw [val_lt,body_lt,frame_lt]
  rfl
noncomputable def frame_prime (v0 v1:Value):Option Value := ((((some v0).bind fun as2_0=>(((some v1).bind fun as4 => (some v1).bind fun bs4 => some (primEvent .mul as4 bs4).2).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>some (.nat 1)) (((((((some v0).bind fun as13 => (some v1).bind fun bs13 => some (primEvent .divmod as13 bs13).2).bind fun as12 => (some (.nat 1)).bind fun bs12=>some (getEvent as12 bs12).2).bind fun as11_0=>((some (.nat 0)).bind fun as11_1=>(some []).bind fun zs11_1=>some (as11_1::zs11_1)).bind fun zs11_0=>some (as11_0::zs11_0)).bind (program.value 2)).bind fun as10 => (some (.nat 1)).bind fun bs10 => some (primEvent .compare as10 bs10).2).bind fun ws9=>onOrder ws9 (fun ps9=>some (.nat 0)) (((some v0).bind fun as20_0=>(((some v1).bind fun as22 => (some (.nat 1)).bind fun bs22 => some (primEvent .add as22 bs22).2).bind fun as20_1=>(some []).bind fun zs20_1=>some (as20_1::zs20_1)).bind fun zs20_0=>some (as20_0::zs20_0)).bind (program.value 4)))
theorem sem_prime (v0 v1:Value):program.value 4 [v0,v1]=frame_prime v0 v1 := by
  rw [val_prime,body_prime,frame_prime]
  rfl
noncomputable def frame_count (v0 v1 v2:Value):Option Value := ((((some v1).bind fun as2_0=>((some v0).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>((some v0).bind fun as6_0=>(((some v1).bind fun as8 => (some (.nat 1)).bind fun bs8 => some (primEvent .add as8 bs8).2).bind fun as6_1=>(((some v2).bind fun as11 => (((some v1).bind fun as13_0=>((some (.nat 2)).bind fun as13_1=>(some []).bind fun zs13_1=>some (as13_1::zs13_1)).bind fun zs13_0=>some (as13_0::zs13_0)).bind (program.value 4)).bind fun bs11 => some (primEvent .add as11 bs11).2).bind fun as6_2=>(some []).bind fun zs6_2=>some (as6_2::zs6_2)).bind fun zs6_1=>some (as6_1::zs6_1)).bind fun zs6_0=>some (as6_0::zs6_0)).bind (program.value 5)) (some v2)
theorem sem_count (v0 v1 v2:Value):program.value 5 [v0,v1,v2]=frame_count v0 v1 v2 := by
  rw [val_count,body_count,frame_count]
  rfl
noncomputable def frame_check (v0:Value):Option Value := ((((some v0).bind fun as2_0=>((some v0).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 2)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>((some v0).bind fun as6_0=>((some (.nat 2)).bind fun as6_1=>((some (.nat 0)).bind fun as6_2=>(some []).bind fun zs6_2=>some (as6_2::zs6_2)).bind fun zs6_1=>some (as6_1::zs6_1)).bind fun zs6_0=>some (as6_0::zs6_0)).bind (program.value 5)) (some (.case ⟨"truth",2⟩ 0 (.tuple [])))
theorem sem_check (v0:Value):program.value 6 [v0]=frame_check v0 := by
  rw [val_check,body_check,frame_check]
  rfl
end LoomE4.Trial604
