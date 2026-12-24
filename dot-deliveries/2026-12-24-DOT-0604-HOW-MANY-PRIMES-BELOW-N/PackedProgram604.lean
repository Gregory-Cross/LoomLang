import Read596
namespace LoomE4.Packed604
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
def body_repeat:Expr := (.caseOf ⟨"repeat","s0"⟩ (.prim ⟨"repeat","s1"⟩ .compare (.call ⟨"repeat","s2"⟩ 3 [(.loc ⟨"repeat","s3"⟩ 1), (.loc ⟨"repeat","s4"⟩ 2)]) (.lit ⟨"repeat","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.call ⟨"repeat","s6"⟩ 4 [(.prim ⟨"repeat","s7"⟩ .bor (.loc ⟨"repeat","s8"⟩ 1) (.prim ⟨"repeat","s9"⟩ .shl (.loc ⟨"repeat","s10"⟩ 1) (.loc ⟨"repeat","s11"⟩ 2))), (.prim ⟨"repeat","s12"⟩ .add (.loc ⟨"repeat","s13"⟩ 2) (.loc ⟨"repeat","s14"⟩ 2)), (.loc ⟨"repeat","s15"⟩ 3)]))] (some (.loc ⟨"repeat","s16"⟩ 0)))
def def_repeat:Def := ⟨"repeat",3,.plain body_repeat⟩
def body_strike:Expr := (.prim ⟨"strike","s0"⟩ .band (.prim ⟨"strike","s1"⟩ .shl (.call ⟨"strike","s2"⟩ 4 [(.lit ⟨"strike","s3"⟩ (.nat 1)), (.loc ⟨"strike","s4"⟩ 0), (.loc ⟨"strike","s5"⟩ 1)]) (.prim ⟨"strike","s6"⟩ .add (.loc ⟨"strike","s7"⟩ 0) (.loc ⟨"strike","s8"⟩ 0))) (.loc ⟨"strike","s9"⟩ 2))
def def_strike:Def := ⟨"strike",3,.plain body_strike⟩
def body_sieve:Expr := (.caseOf ⟨"sieve","s0"⟩ (.prim ⟨"sieve","s1"⟩ .compare (.call ⟨"sieve","s2"⟩ 3 [(.prim ⟨"sieve","s3"⟩ .mul (.loc ⟨"sieve","s4"⟩ 0) (.loc ⟨"sieve","s5"⟩ 0)), (.loc ⟨"sieve","s6"⟩ 1)]) (.lit ⟨"sieve","s7"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.call ⟨"sieve","s8"⟩ 6 [(.prim ⟨"sieve","s9"⟩ .add (.loc ⟨"sieve","s10"⟩ 1) (.lit ⟨"sieve","s11"⟩ (.nat 1))), (.loc ⟨"sieve","s12"⟩ 2), (.loc ⟨"sieve","s13"⟩ 3), (.prim ⟨"sieve","s14"⟩ .band (.loc ⟨"sieve","s15"⟩ 4) (.prim ⟨"sieve","s16"⟩ .bxor (.loc ⟨"sieve","s17"⟩ 3) (.call ⟨"sieve","s18"⟩ 5 [(.loc ⟨"sieve","s19"⟩ 1), (.loc ⟨"sieve","s20"⟩ 2), (.loc ⟨"sieve","s21"⟩ 3)])))]))] (some (.loc ⟨"sieve","s22"⟩ 3)))
def def_sieve:Def := ⟨"sieve",4,.plain body_sieve⟩
def body_fold:Expr := (.caseOf ⟨"fold","s0"⟩ (.prim ⟨"fold","s1"⟩ .compare (.call ⟨"fold","s2"⟩ 3 [(.loc ⟨"fold","s3"⟩ 1), (.loc ⟨"fold","s4"⟩ 2)]) (.lit ⟨"fold","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.letIn ⟨"fold","s6"⟩ (.call ⟨"fold","s7"⟩ 4 [(.prim ⟨"fold","s8"⟩ .sub (.prim ⟨"fold","s9"⟩ .shl (.lit ⟨"fold","s10"⟩ (.nat 1)) (.loc ⟨"fold","s11"⟩ 2)) (.lit ⟨"fold","s12"⟩ (.nat 1))), (.prim ⟨"fold","s13"⟩ .add (.loc ⟨"fold","s14"⟩ 2) (.loc ⟨"fold","s15"⟩ 2)), (.loc ⟨"fold","s16"⟩ 3)]) (.call ⟨"fold","s17"⟩ 7 [(.prim ⟨"fold","s18"⟩ .add (.prim ⟨"fold","s19"⟩ .band (.loc ⟨"fold","s20"⟩ 2) (.loc ⟨"fold","s21"⟩ 0)) (.prim ⟨"fold","s22"⟩ .band (.prim ⟨"fold","s23"⟩ .shr (.loc ⟨"fold","s24"⟩ 2) (.loc ⟨"fold","s25"⟩ 3)) (.loc ⟨"fold","s26"⟩ 0))), (.prim ⟨"fold","s27"⟩ .add (.loc ⟨"fold","s28"⟩ 3) (.loc ⟨"fold","s29"⟩ 3)), (.loc ⟨"fold","s30"⟩ 4)])))] (some (.loc ⟨"fold","s31"⟩ 0)))
def def_fold:Def := ⟨"fold",3,.plain body_fold⟩
def body_pack:Expr := (.caseOf ⟨"pack","s0"⟩ (.prim ⟨"pack","s1"⟩ .compare (.call ⟨"pack","s2"⟩ 3 [(.loc ⟨"pack","s3"⟩ 0), (.lit ⟨"pack","s4"⟩ (.nat 2))]) (.lit ⟨"pack","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.lit ⟨"pack","s6"⟩ (.nat 0)))] (some (.letIn ⟨"pack","s7"⟩ (.prim ⟨"pack","s8"⟩ .sub (.prim ⟨"pack","s9"⟩ .shl (.lit ⟨"pack","s10"⟩ (.nat 1)) (.loc ⟨"pack","s11"⟩ 0)) (.lit ⟨"pack","s12"⟩ (.nat 1))) (.call ⟨"pack","s13"⟩ 7 [(.call ⟨"pack","s14"⟩ 6 [(.lit ⟨"pack","s15"⟩ (.nat 2)), (.loc ⟨"pack","s16"⟩ 1), (.loc ⟨"pack","s17"⟩ 0), (.prim ⟨"pack","s18"⟩ .sub (.loc ⟨"pack","s19"⟩ 0) (.lit ⟨"pack","s20"⟩ (.nat 3)))]), (.lit ⟨"pack","s21"⟩ (.nat 1)), (.loc ⟨"pack","s22"⟩ 1)]))))
def def_pack:Def := ⟨"pack",1,.plain body_pack⟩
def body_check:Expr := (.caseOf ⟨"check","s0"⟩ (.prim ⟨"check","s1"⟩ .compare (.call ⟨"check","s2"⟩ 2 [(.loc ⟨"check","s3"⟩ 0), (.loc ⟨"check","s4"⟩ 0)]) (.lit ⟨"check","s5"⟩ (.nat 1))) ⟨"order",3⟩ [(1,(.call ⟨"check","s6"⟩ 8 [(.loc ⟨"check","s7"⟩ 1)]))] (some (.lit ⟨"check","s8"⟩ (.case ⟨"truth",2⟩ 0 (.tuple [])))))
def def_check:Def := ⟨"check",1,.plain body_check⟩
def program:Program := ⟨[],[def_eqResult,def_ltResult,def_eq,def_lt,def_repeat,def_strike,def_sieve,def_fold,def_pack,def_check],9⟩
theorem val_eqResult (vs:List Value):program.value 0 vs=(firstMatch rules_eqResult vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_eqResult) rfl rfl
theorem val_ltResult (vs:List Value):program.value 1 vs=(firstMatch rules_ltResult vs).bind fun r=>ev program.value r.1 r.2 := value_ruled (d:=def_ltResult) rfl rfl
theorem val_eq (vs:List Value):program.value 2 vs=ev program.value vs body_eq := value_plain (d:=def_eq) rfl rfl
theorem val_lt (vs:List Value):program.value 3 vs=ev program.value vs body_lt := value_plain (d:=def_lt) rfl rfl
theorem val_repeat (vs:List Value):program.value 4 vs=ev program.value vs body_repeat := value_plain (d:=def_repeat) rfl rfl
theorem val_strike (vs:List Value):program.value 5 vs=ev program.value vs body_strike := value_plain (d:=def_strike) rfl rfl
theorem val_sieve (vs:List Value):program.value 6 vs=ev program.value vs body_sieve := value_plain (d:=def_sieve) rfl rfl
theorem val_fold (vs:List Value):program.value 7 vs=ev program.value vs body_fold := value_plain (d:=def_fold) rfl rfl
theorem val_pack (vs:List Value):program.value 8 vs=ev program.value vs body_pack := value_plain (d:=def_pack) rfl rfl
theorem val_check (vs:List Value):program.value 9 vs=ev program.value vs body_check := value_plain (d:=def_check) rfl rfl
def onOrder (w:Value) (a:Value→Option Value) (b:Option Value):Option Value := match w with | .case c j p => if c=⟨"order",3⟩ then if 1=j then a p else b else some .none | _=>some .none
noncomputable def frame_eq (v0 v1:Value):Option Value := (((some v0).bind fun as1 => (some v1).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun as0_0=>(some []).bind fun zs0_0=>some (as0_0::zs0_0)).bind (program.value 0)
theorem sem_eq (v0 v1:Value):program.value 2 [v0,v1]=frame_eq v0 v1 := by
  rw [val_eq,body_eq,frame_eq]
  rfl
noncomputable def frame_lt (v0 v1:Value):Option Value := (((some v0).bind fun as1 => (some v1).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun as0_0=>(some []).bind fun zs0_0=>some (as0_0::zs0_0)).bind (program.value 1)
theorem sem_lt (v0 v1:Value):program.value 3 [v0,v1]=frame_lt v0 v1 := by
  rw [val_lt,body_lt,frame_lt]
  rfl
noncomputable def frame_repeat (v0 v1 v2:Value):Option Value := ((((some v1).bind fun as2_0=>((some v2).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>(((some v0).bind fun as7 => ((some v0).bind fun as9 => (some v1).bind fun bs9 => some (primEvent .shl as9 bs9).2).bind fun bs7 => some (primEvent .bor as7 bs7).2).bind fun as6_0=>(((some v1).bind fun as12 => (some v1).bind fun bs12 => some (primEvent .add as12 bs12).2).bind fun as6_1=>((some v2).bind fun as6_2=>(some []).bind fun zs6_2=>some (as6_2::zs6_2)).bind fun zs6_1=>some (as6_1::zs6_1)).bind fun zs6_0=>some (as6_0::zs6_0)).bind (program.value 4)) (some v0)
theorem sem_repeat (v0 v1 v2:Value):program.value 4 [v0,v1,v2]=frame_repeat v0 v1 v2 := by
  rw [val_repeat,body_repeat,frame_repeat]
  rfl
noncomputable def frame_strike (v0 v1 v2:Value):Option Value := ((((some (.nat 1)).bind fun as2_0=>((some v0).bind fun as2_1=>((some v1).bind fun as2_2=>(some []).bind fun zs2_2=>some (as2_2::zs2_2)).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 4)).bind fun as1 => ((some v0).bind fun as6 => (some v0).bind fun bs6 => some (primEvent .add as6 bs6).2).bind fun bs1 => some (primEvent .shl as1 bs1).2).bind fun as0 => (some v2).bind fun bs0 => some (primEvent .band as0 bs0).2
theorem sem_strike (v0 v1 v2:Value):program.value 5 [v0,v1,v2]=frame_strike v0 v1 v2 := by
  rw [val_strike,body_strike,frame_strike]
  rfl
noncomputable def frame_sieve (v0 v1 v2 v3:Value):Option Value := (((((some v0).bind fun as3 => (some v0).bind fun bs3 => some (primEvent .mul as3 bs3).2).bind fun as2_0=>((some v1).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>(((some v0).bind fun as9 => (some (.nat 1)).bind fun bs9 => some (primEvent .add as9 bs9).2).bind fun as8_0=>((some v1).bind fun as8_1=>((some v2).bind fun as8_2=>(((some v3).bind fun as14 => ((some v2).bind fun as16 => (((some v0).bind fun as18_0=>((some v1).bind fun as18_1=>((some v2).bind fun as18_2=>(some []).bind fun zs18_2=>some (as18_2::zs18_2)).bind fun zs18_1=>some (as18_1::zs18_1)).bind fun zs18_0=>some (as18_0::zs18_0)).bind (program.value 5)).bind fun bs16 => some (primEvent .bxor as16 bs16).2).bind fun bs14 => some (primEvent .band as14 bs14).2).bind fun as8_3=>(some []).bind fun zs8_3=>some (as8_3::zs8_3)).bind fun zs8_2=>some (as8_2::zs8_2)).bind fun zs8_1=>some (as8_1::zs8_1)).bind fun zs8_0=>some (as8_0::zs8_0)).bind (program.value 6)) (some v3)
theorem sem_sieve (v0 v1 v2 v3:Value):program.value 6 [v0,v1,v2,v3]=frame_sieve v0 v1 v2 v3 := by
  rw [val_sieve,body_sieve,frame_sieve]
  rfl
noncomputable def frame_fold (v0 v1 v2:Value):Option Value := ((((some v1).bind fun as2_0=>((some v2).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>(((((some (.nat 1)).bind fun as9 => (some v1).bind fun bs9 => some (primEvent .shl as9 bs9).2).bind fun as8 => (some (.nat 1)).bind fun bs8 => some (primEvent .sub as8 bs8).2).bind fun as7_0=>(((some v1).bind fun as13 => (some v1).bind fun bs13 => some (primEvent .add as13 bs13).2).bind fun as7_1=>((some v2).bind fun as7_2=>(some []).bind fun zs7_2=>some (as7_2::zs7_2)).bind fun zs7_1=>some (as7_1::zs7_1)).bind fun zs7_0=>some (as7_0::zs7_0)).bind (program.value 4)).bind fun ps6=>((((some v0).bind fun as19 => (some ps6).bind fun bs19 => some (primEvent .band as19 bs19).2).bind fun as18 => (((some v0).bind fun as23 => (some v1).bind fun bs23 => some (primEvent .shr as23 bs23).2).bind fun as22 => (some ps6).bind fun bs22 => some (primEvent .band as22 bs22).2).bind fun bs18 => some (primEvent .add as18 bs18).2).bind fun as17_0=>(((some v1).bind fun as27 => (some v1).bind fun bs27 => some (primEvent .add as27 bs27).2).bind fun as17_1=>((some v2).bind fun as17_2=>(some []).bind fun zs17_2=>some (as17_2::zs17_2)).bind fun zs17_1=>some (as17_1::zs17_1)).bind fun zs17_0=>some (as17_0::zs17_0)).bind (program.value 7)) (some v0)
theorem sem_fold (v0 v1 v2:Value):program.value 7 [v0,v1,v2]=frame_fold v0 v1 v2 := by
  rw [val_fold,body_fold,frame_fold]
  rfl
noncomputable def frame_pack (v0:Value):Option Value := ((((some v0).bind fun as2_0=>((some (.nat 2)).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 3)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>some (.nat 0)) ((((some (.nat 1)).bind fun as9 => (some v0).bind fun bs9 => some (primEvent .shl as9 bs9).2).bind fun as8 => (some (.nat 1)).bind fun bs8 => some (primEvent .sub as8 bs8).2).bind fun ps7=>((((some (.nat 2)).bind fun as14_0=>((some v0).bind fun as14_1=>((some ps7).bind fun as14_2=>(((some ps7).bind fun as18 => (some (.nat 3)).bind fun bs18 => some (primEvent .sub as18 bs18).2).bind fun as14_3=>(some []).bind fun zs14_3=>some (as14_3::zs14_3)).bind fun zs14_2=>some (as14_2::zs14_2)).bind fun zs14_1=>some (as14_1::zs14_1)).bind fun zs14_0=>some (as14_0::zs14_0)).bind (program.value 6)).bind fun as13_0=>((some (.nat 1)).bind fun as13_1=>((some v0).bind fun as13_2=>(some []).bind fun zs13_2=>some (as13_2::zs13_2)).bind fun zs13_1=>some (as13_1::zs13_1)).bind fun zs13_0=>some (as13_0::zs13_0)).bind (program.value 7))
theorem sem_pack (v0:Value):program.value 8 [v0]=frame_pack v0 := by
  rw [val_pack,body_pack,frame_pack]
  rfl
noncomputable def frame_check (v0:Value):Option Value := ((((some v0).bind fun as2_0=>((some v0).bind fun as2_1=>(some []).bind fun zs2_1=>some (as2_1::zs2_1)).bind fun zs2_0=>some (as2_0::zs2_0)).bind (program.value 2)).bind fun as1 => (some (.nat 1)).bind fun bs1 => some (primEvent .compare as1 bs1).2).bind fun ws0=>onOrder ws0 (fun ps0=>((some v0).bind fun as6_0=>(some []).bind fun zs6_0=>some (as6_0::zs6_0)).bind (program.value 8)) (some (.case ⟨"truth",2⟩ 0 (.tuple [])))
theorem sem_check (v0:Value):program.value 9 [v0]=frame_check v0 := by
  rw [val_check,body_check,frame_check]
  rfl
end LoomE4.Packed604
