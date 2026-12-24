import Lean
open Lean Elab Command

def seq (tag : String) (xs : List String) : String :=
  tag ++ toString xs.length ++ ":" ++ String.join (xs.map fun s => toString s.utf8ByteSize ++ ":" ++ s)
partial def nameCode : Name → String
  | .anonymous => "A"
  | .str p s => seq "S" [nameCode p, s]
  | .num p n => seq "N" [nameCode p, toString n]
def names (xs : List Name) := seq "names" (xs.map nameCode)
def ns (xs : List Nat) := seq "nats" (xs.map toString)
def bs (xs : List Bool) := seq "bools" (xs.map toString)
def binder : BinderInfo → String
  | .default => "explicit" | .implicit => "implicit"
  | .strictImplicit => "strict" | .instImplicit => "instance"
partial def lvl (params : List Name) : Level → Except String String
  | .zero => pure "0"
  | .succ a => do pure (seq "succ" [← lvl params a])
  | .max a b => do pure (seq "max" [← lvl params a, ← lvl params b])
  | .imax a b => do pure (seq "imax" [← lvl params a, ← lvl params b])
  | .param p => if params.contains p then pure (seq "param" [toString (params.idxOf p)]) else throw "unbound universe"
  | .mvar _ => throw "universe metavariable"

partial def expr (ps : List Name) : Expr → Except String String
  | .bvar k => pure (seq "bound" [toString k])
  | .fvar _ => throw "free variable"
  | .mvar _ => throw "expression metavariable"
  | .sort u => do pure (seq "sort" [← lvl ps u])
  | .const n us => do pure (seq "constant" (nameCode n :: (← us.mapM (lvl ps))))
  | .app f a => do pure (seq "app" [← expr ps f, ← expr ps a])
  | .lam _ t b i => do pure (seq "lambda" [binder i, ← expr ps t, ← expr ps b])
  | .forallE _ t b i => do pure (seq "forall" [binder i, ← expr ps t, ← expr ps b])
  | .letE _ t v b nd => do pure (seq "let" [toString nd, ← expr ps t, ← expr ps v, ← expr ps b])
  | .lit (.natVal n) => pure (seq "nat" [toString n])
  | .lit (.strVal s) => pure (seq "str" [s])
  | .mdata _ e => expr ps e
  | .proj n i e => do pure (seq "proj" [nameCode n, toString i, ← expr ps e])

partial def refs (e : Expr) (a : Std.HashSet Name) : Std.HashSet Name :=
  match e with
  | .const n _ => a.insert n
  | .proj n _ x => refs x (a.insert n)
  | .app f x => refs x (refs f a)
  | .lam _ t x _ | .forallE _ t x _ => refs x (refs t a)
  | .letE _ t v x _ => refs x (refs v (refs t a))
  | .mdata _ x => refs x a
  | _ => a

def hint : ReducibilityHints → String
  | .opaque => "opaque" | .abbrev => "abbrev" | .regular _ => "regular"
def safety : DefinitionSafety → String
  | .safe => "safe" | .unsafe => "unsafe" | .partial => "partial"
def quotKind : QuotKind → String
  | .type => "type" | .ctor => "ctor" | .lift => "lift" | .ind => "ind"

def record (i : ConstantInfo) : Except String (String × List Name × Bool) := do
  let ps := i.levelParams
  let mut es := [i.type]
  let mut more := []
  let mut isDef := false
  let k ← match i with
    | .axiomInfo d => pure (seq "axiom" [toString d.isUnsafe])
    | .thmInfo _ => pure "theorem"
    | .defnInfo d =>
      es := es ++ [d.value]; more := d.all; isDef := true
      pure (seq "definition" [hint d.hints, safety d.safety, names d.all])
    | .opaqueInfo d =>
      es := es ++ [d.value]; more := d.all; isDef := true
      pure (seq "opaque" [toString d.isUnsafe, names d.all])
    | .inductInfo d =>
      more := d.all ++ d.ctors
      pure (seq "inductive" [ns [d.numParams,d.numIndices,d.numNested],
        bs [d.isRec,d.isUnsafe,d.isReflexive], names d.all,names d.ctors])
    | .ctorInfo d =>
      more := [d.induct]
      pure (seq "constructor" [nameCode d.induct, ns [d.cidx,d.numParams,d.numFields],toString d.isUnsafe])
    | .recInfo d =>
      more := d.all ++ d.rules.map (·.ctor); es := es ++ d.rules.map (·.rhs)
      pure (seq "recursor" [names d.all,ns [d.numParams,d.numIndices,d.numMotives,d.numMinors],
        bs [d.k,d.isUnsafe],seq "rules" (d.rules.map fun r => seq "rule" [nameCode r.ctor,toString r.nfields])])
    | .quotInfo d => pure (seq "quotient" [quotKind d.kind])
  let body ← es.mapM (expr ps)
  let rs := (es.foldl (fun a e => refs e a) ({} : Std.HashSet Name)).toList ++ more
  pure (seq "decl" ([nameCode i.name,toString ps.length,k] ++ body),rs,isDef)

partial def collect (env : Environment) (todo : List Name)
    (seen : Std.HashSet Name) (cache : Std.HashMap Name (List Name × Bool)) :
    IO (Std.HashSet Name × Std.HashMap Name (List Name × Bool)) := do
  match todo with
  | [] => pure (seen,cache)
  | n::rest =>
    if seen.contains n then collect env rest seen cache else
    let (deps,cache) ← match cache[n]? with
      | some (ds,b) => pure (ds,cache)
      | none => do
        let some i := env.find? n | throw (IO.userError s!"missing {n}")
        let (body,ds,b) ← match record i with
          | .ok x => pure x
          | .error e => throw (IO.userError s!"{n}: {e}")
        IO.println ("REC " ++ (Json.arr #[toJson (nameCode n),toJson body,toJson b]).compress)
        pure (ds,cache.insert n (ds,b))
    collect env (deps ++ rest) (seen.insert n) cache

elab "fingerprint " ids:ident+ : command => do
  let env ← getEnv
  let mut cache : Std.HashMap Name (List Name × Bool) := {}
  for id in ids do
    let n := id.getId
    let some (.thmInfo _) := env.find? n | throwError "not a theorem: {n}"
    let (ss,c) ← collect env [n] {} cache
    cache := c
    IO.println ("ROOT " ++ (Json.arr #[toJson n.toString,toJson (nameCode n),
      toJson ((ss.toList.map nameCode).mergeSort (· ≤ ·))]).compress)
