import CoreRepaired
/- Reviewer's program maker for RankCheck.lean and GrantCheck.lean, card 0238 -/
open LoomTrial

/-- a written tree; `s` is the leaf-sharing form `add a a` -/
inductive T where
  | lit (l : String) | par | loc | unit | tup1 (a : T) | tup (a b : T) | len (a : T)
  | let_ (a b : T) | get (a b : T) | add (a b : T) | sub (a b : T) | dbl (a : T)
  | call (f : String) (a : T) | call2 (a b : T)

/-- number the sites; the `loc` binder is always d.l, which shadows (inner let wins) -/
def T.emit (p : String) : T → Nat → (Site × List (Site × Op) × Nat)
  | t, n =>
    let me := toString n
    match t with
    | .lit l => (me, [(me,.literal l)], n+1)
    | .par => (me, [(me,.localRef p)], n+1)
    | .loc => (me, [(me,.localRef "l")], n+1)
    | .unit => (me, [(me,.makeTuple [])], n+1)
    | .tup1 a => let (x,xs,k) := a.emit p (n+1); (me,(me,.makeTuple [x])::xs,k)
    | .len a => let (x,xs,k) := a.emit p (n+1); (me,(me,.getLength x)::xs,k)
    | .dbl a => let (x,xs,k) := a.emit p (n+1); (me,(me,.add x x)::xs,k)
    | .call f a => let (x,xs,k) := a.emit p (n+1); (me,(me,.call f [x])::xs,k)
    | .tup a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.makeTuple [x,y])::xs++ys,j)
    | .let_ a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.binding "l" x y)::xs++ys,j)
    | .get a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.getField x y)::xs++ys,j)
    | .add a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.add x y)::xs++ys,j)
    | .sub a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.sub x y)::xs++ys,j)
    | .call2 a b => let (x,xs,k) := a.emit p (n+1); let (y,ys,j) := b.emit p k; (me,(me,.call "h" [x,y])::xs++ys,j)

def lcg (s : Nat) : Nat := (s * 6364136223846793005 + 1442695040888963407) % 2^64
-- pseudo-random tree with fuel; `inl` says whether the let binder is in scope
instance : Inhabited T := ⟨.unit⟩
partial def gen : Nat → Bool → Nat → T × Nat
  | 0, inl, s => let s := lcg s; let r := (s / 2^33) % 7
    ((if r = 0 then .lit "one" else if r = 1 then .lit "three" else if r = 2 then .lit "zero" else if r = 3 then .lit "pair"
      else if r = 4 && inl then .loc else if r = 5 then .unit else .par), s)
  | f+1, inl, s =>
    let s := lcg s
    let r := (s / 2^33) % 15
    let un (k : T → T) := let (a,s) := gen f inl s; (k a,s)
    let two (i : Bool) (k : T → T → T) := let (a,s) := gen f inl s; let (b,s) := gen f i s; (k a b,s)
    match r with
    | 0 => un .tup1 | 1 => two inl .tup | 2 => un .len | 3 | 4 => two true .let_ | 5 => two inl .get
    | 6 => two inl .add | 7 => two inl .sub | 8 => un .dbl | 9 | 10 => un (.call "f") | 11 => un (.call "d")
    | 12 => two inl .call2 | _ => gen 0 inl s

def mk (d f h : T) (off : VName) (g : Pair) (sch : Option Schedule) : Start :=
  let one' (p : String) (t : T) (ps : List String) : Definition := let (r,ss,_) := t.emit p 0; ⟨ps,r,ss⟩
  let s := makeStart "0" [] g off [(p13,.tuple [one,three]),(zed,.natural 0)] [("pair",p13),("zero",zed)]
  {s with defs := [("d",one' "d.p" d ["d.p"]),("f",one' "f.p" f ["f.p"]),("h",one' "h.q" h ["h.p","h.q"])],
          selection := some ⟨⟨"d","0"⟩,1⟩, schedule := sch}

def panel (n seed : Nat) : List Start := Id.run do
  let mut out := []
  let mut s := seed
  for i in [0:n] do
    let (d,s1) := gen (1 + i%4) false s
    let (f,s2) := gen (i%4) false s1
    let (h,s3) := gen (i%3) false s2
    s := lcg s3
    let g : Pair := [⟨0,0⟩,⟨3,0⟩,⟨7,2⟩,⟨12,40⟩,⟨30,6⟩,⟨60,60⟩,⟨150,200⟩].getD ((s/2^30)%7) ⟨60,60⟩
    let sch : Option Schedule := match (s/2^40)%12 with
      | 0 => some ⟨⟨"d","0"⟩,1,.beforeQuote,"x"⟩ | 1 => some ⟨⟨"d","0"⟩,1,.hold,"x"⟩ | 2 => some ⟨⟨"d","0"⟩,1,.commit,"x"⟩
      | 3 => some ⟨⟨"f","0"⟩,2,.commit,"x"⟩ | _ => none
    out := mk d f h (if s/2^50 % 3 = 0 then p13 else three) g sch :: out
  return out
