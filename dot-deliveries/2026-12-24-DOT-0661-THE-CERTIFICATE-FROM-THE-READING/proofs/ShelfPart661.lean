import ShelfData661
import TreeComplete661
import LoomE4.Total
namespace LoomE4.Shelf661
open LoomE4.Decode LoomE4.Document652
set_option maxHeartbeats 5000000

def ordinaryNode661 : J→Bool
 | .arr [.str "case_of",_,.str _,.arr _,_]=>false
 | _=>true
def ordinarySites661 (xs:List (String×J)):Bool :=
  xs.all fun p=>ordinaryNode661 p.2

theorem ordinary_lookup661 (xs:List (String×J))(h:ordinarySites661 xs=true)
   (o name:String)(subject els:J)(arms:List J):
   xs.lookup o≠some (.arr [.str "case_of",subject,.str name,.arr arms,els]) := by
  induction xs with
  | nil=>simp [List.lookup]
  | cons pair xs ih=>
    rcases pair with ⟨key,j⟩
    have ⟨hj,ht⟩:ordinaryNode661 j=true ∧ ordinarySites661 xs=true:=by
      simpa [ordinarySites661] using h
    intro he
    by_cases hk:o=key
    · subst key
      simp [List.lookup] at he
      subst j
      simp [ordinaryNode661] at hj
    · have ht':xs.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]):=by
        have hk' : (o==key)=false := by simpa using hk
        simpa [List.lookup,hk'] using he
      exact ih ht ht'
theorem ordinary_noanalysis661 (d:DefDoc)(h:ordinarySites661 d.sites=true):NoAnalysis d :=
  ordinary_lookup661 d.sites h

-- Separate explicit source-field decomposition for this ordinary shelf
-- fragment. Check the fragment hypotheses; never replace admission.
structure SourceFragment661 where
  cx : Ctx
  e : Nat
  input : Value
  grant : Pair
  st : St

def sourceFragment661 (j:J):R SourceFragment661:=do
  let top ← j.closed "document" ["batch","start","context","pool","admissions","offered","grant","declarations","program","selection","builtin_pool"]
  let m:=Decode.get "document" top
  let pool ← (← (← m "pool").members "pool").mapM fun (r,e)=>do return (r,← entry e)
  let (_,values) ← (pool.forM fun (r,_)=>discard (build pool [] r)).run []
  let program ← (← m "program").closed "program" ["entry","definitions"]
  let entryName ← (← Decode.get "program" program "entry").string "entry"
  let defs ← (← (← Decode.get "program" program "definitions").members "definitions").mapM fun (n,d)=>defDoc n d
  let some e := defs.findIdx? (·.name==entryName) | bad "fragment entry"
  let declared ← declarations (← m "declarations")
  let reserved ← (← m "builtin_pool").list "builtin_pool"
  if !declared.isEmpty || !reserved.isEmpty then bad "different source fragment"
  let context ← (← m "context").members "context"
  let desc ← (← Decode.get "context" context "descriptors").members "descriptors"
  if desc.lookup "profile" != some (.str "a3b-pair") then bad "different profile"
  let cx:Ctx:=⟨[option,order,truth],pool,values,defs,true,false⟩
  let admissions ← (← m "admissions").members "admissions"
  let .arr [.str handle] ← m "offered" | bad "fragment offered"
  let some (.str label) := admissions.lookup handle | bad "fragment admission"
  let some input := values.lookup label | bad "fragment input"
  let grant ← (← m "grant").members "grant"
  let (some (.num w),some (.num c)) := (grant.lookup "W",grant.lookup "C") | bad "fragment grant"
  let (_,st) ← (rootGrounds cx label).run {}
  return ⟨cx,e,input,⟨w,c⟩,st⟩

def defsResult661 (s:SourceFragment661):R (List Def×St) :=
  (s.cx.defs.mapM (Decode.definition s.cx)).run s.st

def execShelf661 (j:J)(b:ByteArray):R (Bool×Bool×Bool×Option (Nat×Pair)):=do
  let sf←sourceFragment661 j
  let (defs,post)←defsResult661 sf
  let doc←documentOfBytes b
  if !doc.grounds.isEmpty then bad "not admitted"
  let st←doc.start
  let some text:=String.fromUTF8? b | bad "UTF8"
  let raw←read text
  let sameSource:=raw==j
  let sameProgram:=reprStr st.program==reprStr (Program.mk [] defs sf.e)
  let sameInput:=reprStr st.input==reprStr sf.input && reprStr st.allowance==reprStr sf.grant && reprStr st.schedule==reprStr (none : Schedule)
  let sameGrounds:=post.grounds==doc.grounds
  let ordinary:=sf.cx.defs.all fun d=>ordinarySites661 d.sites
  let run:=runFor st.program st.schedule 1000 (LoomE4.start st.input st.allowance)
  let r:=match run with
    | some o=>match o.result with
      | .returned (.nat n)=>some (n,total o.trace)
      | _=>none
    | none=>none
  return (sameSource,sameProgram && sameInput && sameGrounds,ordinary,r)
#eval execShelf661 raw1 bytes1
#eval execShelf661 raw2 bytes2
#eval execShelf661 raw3 bytes3
#print axioms ordinary_noanalysis661
end LoomE4.Shelf661
