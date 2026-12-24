import Carried.Table.Program
import Carried.Table.Raw
import Carried.Table.Price
import Carried.Table.TableHistory
namespace LoomE4.TableShelf
open LoomE4 Table14
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

/-! Program 14 has the two definitions, as number 4 and number 5. -/
theorem has_read : program.defs[4]? = some (readDef "read" 4) := rfl
theorem has_change : program.defs[5]? = some (changeDef "change" 5) := rfl

theorem read_raw (t k : Value) : program.value 4 [t,k] = rawRead t k := read_raw_any has_read t k
theorem change_raw (t k v : Value) : program.value 5 [t,k,v] = rawChange t k v := change_raw_any has_change t k v

abbrev RuleBody := Ruled program
theorem invoke_read {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains program env es args p) (h:RuleBody body_read args v q) :
    Computes program env (.call s 4 es) v (p+callQuote.price+q) := invoke_read_any has_read ha h
theorem invoke_change {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains program env es args p) (h:RuleBody body_change args v q) :
    Computes program env (.call s 5 es) v (p+callQuote.price+q) := invoke_change_any has_change ha h
theorem read_rule (t:Table14.Tree Value) (k:Table14.Key) (v:Value) (hr:Table14.read t k=some v) :
    RuleBody body_read [encTree t,encWay k] v (readPrice k) := read_rule_any (n:="read") has_read t k v hr
theorem change_rule (t:Table14.Tree Value) (k:Table14.Key) (v:Value) (u:Table14.Tree Value) (hr:Table14.change t k v=some u) :
    RuleBody body_change [encTree t,encWay k,v] (encTree u) (changePrice k v) := change_rule_any (m:="change") has_change t k v u hr

def encChanges : List (Table14.Key × Value) → Value
  | [] => .case ⟨"list",2⟩ 0 (.tuple [])
  | (k,v)::xs => .case ⟨"list",2⟩ 1 (.tuple [encWay k,v,encChanges xs])

def writesPrice (xs:List (Table14.Key × Value)) : Pair :=
  ⟨1+(xs.map fun kv=>34*kv.1.length+kv.2.h+22).sum,
     (xs.map fun kv=>5*kv.1.length+2).sum⟩

theorem invoke_writes {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains program env es args p) (h:RuleBody body_writes args v q) :
    Computes program env (.call s 2 es) v (p+callQuote.price+q) := by
  obtain ⟨bs,e,hm,hc⟩:=h
  exact computes_call_ruled ha (d:=def_writes) rfl rfl hm hc

theorem get_field {env:List Value} {s s' s'':Site} {vs:List Value} {i n:Nat} {v:Value}
    (henv:env[n]?=some (.tuple vs))
    (hi:vs[i]?=some v) :
    Computes program env (.get s (.loc s' n) (.lit s'' (.nat i))) v ⟨4+bits i,0⟩ :=
  (computes_get_inside (computes_loc henv) computes_lit hi).cast (by
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> omega)

theorem writes_rule (t:Table14.Tree Value) (xs:List (Table14.Key × Value)) (u:Table14.Tree Value)
    (hr:Table14.writeAll t xs=some u) :
    RuleBody body_writes [encTree t,encChanges xs] (encTree u) (writesPrice xs) := by
  induction xs generalizing t u with
  | nil=>
    simp [Table14.writeAll] at hr;subst u
    exact ⟨[encTree t],_,rfl, computes_loc rfl⟩
  | cons kv xs ih=>
    rcases kv with ⟨k,v⟩
    rw [Table14.writeAll] at hr
    cases hw:Table14.change t k v with
    | none=>simp [hw] at hr
    | some w=>
      simp only [hw,Option.bind_some] at hr
      have hchange:=change_rule t k v w hw
      have hwrites:=ih w u hr
      refine ⟨[encTree t,.tuple [encWay k,v,encChanges xs]],_,rfl,?_⟩
      apply Computes.cast (invoke_writes (obtains_two
        (invoke_change (obtains_cons (computes_loc (i:=0) rfl)
          (obtains_two (get_field (i:=0) (n:=1) rfl rfl) (get_field (i:=1) (n:=1) rfl rfl))) hchange)
        (get_field (i:=2) (n:=1) rfl rfl)) hwrites)
      apply Pair.ext' <;> simp [writesPrice,changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide] <;> omega

theorem writes_price_fixed (d:Nat) (xs:List (Table14.Key×Value))
    (hx:∀ kv∈xs,kv.1.length=d) :
    writesPrice xs = ⟨xs.length*(34*d+22)+1+(xs.map fun kv=>kv.2.h).sum,xs.length*(5*d+2)⟩ := by
  induction xs with
  | nil=>simp [writesPrice]
  | cons kv xs ih=>
    have hk:=hx kv (by simp)
    have hb:=ih (fun v hm=>hx v (List.mem_cons_of_mem _ hm))
    have hw:=congrArg Pair.W hb
    have hc:=congrArg Pair.C hb
    simp [writesPrice,Nat.add_mul,Nat.mul_add] at hw hc
    apply Pair.ext' <;> simp [writesPrice,hk,Nat.add_mul,Nat.mul_add] <;> omega
end LoomE4.TableShelf
