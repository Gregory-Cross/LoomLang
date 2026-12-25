import LoomE4.WrittenOne
/-
A file that Lean's kernel can check. The kernel is slow with strings and fast with whole numbers, so a small tool (`CodedFile.lean`) writes the tree of a document with
numbers for its names, and the whole file as one number. Nothing of what the tool does is believed: the kernel computes the file back from the tree, and the program,
the input and the allowance out of it, and the theorems here say that this is what the file says.
-/
namespace LoomE4.Written.Coded
open Decode (J)

/-! ## Names as numbers -/

/-- The letters of a name: the digits of its number to the base 256, the highest first. -/
def lettersIn : Nat → Nat → List Char → List Char
  | 0, _, cs => cs
  | f + 1, n, cs => bif Nat.beq n 0 then cs else lettersIn f (n / 256) (Char.ofNat (n % 256) :: cs)
def letters (n : Nat) : List Char := lettersIn (Nat.log2 n + 1) n []
def nm (n : Nat) : String := String.ofList (letters n)

/-- The number of a text. -/
def number (cs : List Char) : Nat := cs.foldl (fun a c => a * 256 + c.toNat) 0

theorem toNat_ofNat {k : Nat} (h : k < 256) : (Char.ofNat k).toNat = k := by
  have : k.isValidChar := .inl (by omega)
  simp [Char.ofNat, this, Char.toNat, Char.ofNatAux, UInt32.toNat]

theorem number_append (a b : List Char) (x : Nat) : (a ++ b).foldl (fun a c => a * 256 + c.toNat) x = b.foldl (fun a c => a * 256 + c.toNat) (a.foldl (fun a c => a * 256 + c.toNat) x) :=
  List.foldl_append

theorem lettersIn_eq (f : Nat) : ∀ n cs, n < 2 ^ f → ∃ l, lettersIn f n cs = l ++ cs ∧ number l = n ∧ ∀ c ∈ l, c.toNat < 256 := by
  induction f with
  | zero => intro n cs h; exact ⟨[], rfl, by simp at h; subst h; rfl, by simp⟩
  | succ f ih =>
    intro n cs h
    unfold lettersIn
    cases e : Nat.beq n 0 with
    | true => rw [Nat.eq_of_beq_eq_true e]; exact ⟨[], rfl, rfl, by simp⟩
    | false =>
      obtain ⟨l, h1, h2, h3⟩ := ih (n / 256) (Char.ofNat (n % 256) :: cs) (by rw [Nat.pow_succ] at h; omega)
      have hk : (Char.ofNat (n % 256)).toNat = n % 256 := toNat_ofNat (Nat.mod_lt _ (by decide))
      refine ⟨l ++ [Char.ofNat (n % 256)], by simpa using h1, ?_, ?_⟩
      · unfold number at h2 ⊢
        rw [List.foldl_append, h2, List.foldl_cons, List.foldl_nil, hk]; omega
      · intro c hc
        rcases List.mem_append.1 hc with hc | hc
        · exact h3 c hc
        · rw [List.mem_singleton.1 hc, hk]; exact Nat.mod_lt _ (by decide)

theorem number_letters (n : Nat) : number (letters n) = n ∧ ∀ c ∈ letters n, c.toNat < 256 := by
  obtain ⟨l, h1, h2, h3⟩ := lettersIn_eq (Nat.log2 n + 1) n [] Nat.lt_log2_self
  unfold letters; rw [h1, List.append_nil]; exact ⟨h2, h3⟩

theorem nm_inj {m n : Nat} : nm m = nm n ↔ m = n := by
  refine ⟨fun h => ?_, fun h => h ▸ rfl⟩
  have : letters m = letters n := String.ofList_injective h
  rw [← (number_letters m).1, this, (number_letters n).1]

theorem nm_beq (m n : Nat) : (nm m == nm n) = Nat.beq m n := by
  rw [Bool.eq_iff_iff, beq_iff_eq, nm_inj]; exact ⟨fun h => h ▸ Nat.beq_refl _, Nat.eq_of_beq_eq_true⟩

/-! ## Trees with numbers for names -/

inductive K where
  | null
  | num (n : Nat)
  | str (s : Nat)
  | arr (l : List K)
  | obj (l : List (Nat × K))

mutual
def K.dec : K → J
  | .null => .null
  | .num n => .num n
  | .str s => .str (nm s)
  | .arr l => .arr (decAll l)
  | .obj l => .obj (decMembers l)
def decAll : List K → List J
  | [] => []
  | k :: l => k.dec :: decAll l
def decMembers : List (Nat × K) → List (String × J)
  | [] => []
  | (n, k) :: l => (nm n, k.dec) :: decMembers l
end

theorem decAll_eq (l : List K) : decAll l = l.map K.dec := by induction l with | nil => rfl | cons k l ih => rw [decAll, ih]; rfl
theorem decMembers_eq (l : List (Nat × K)) : decMembers l = l.map fun p => (nm p.1, p.2.dec) := by
  induction l with | nil => rfl | cons k l ih => rw [decMembers, ih]; rfl

def find : List (Nat × K) → Nat → Option K
  | [], _ => none
  | (m, k) :: l, n => bif Nat.beq n m then some k else find l n

theorem find_has {l : List (Nat × K)} {n : Nat} {k : K} (h : find l n = some k) : Has (K.obj l).dec (nm n) k.dec := by
  rw [K.dec, has_obj]
  induction l with
  | nil => cases h
  | cons p l ih =>
    obtain ⟨m, k'⟩ := p
    unfold find at h
    rw [decMembers, List.lookup_cons, nm_beq]
    cases e : Nat.beq n m with
    | true => rw [e] at h; cases h; rfl
    | false => rw [e] at h; exact ih h

/-! ## The file -/

/-- A text as its number and its length. -/
structure Piece where
  value : Nat
  size : Nat
def Piece.add (a b : Piece) : Piece := ⟨a.value * 256 ^ b.size + b.value, a.size + b.size⟩
def Piece.of (cs : List Char) : Piece := ⟨number cs, cs.length⟩

theorem number_from (b : List Char) (x : Nat) : b.foldl (fun a c => a * 256 + c.toNat) x = x * 256 ^ b.length + number b := by
  unfold number
  induction b generalizing x with
  | nil => simp
  | cons c b ih =>
    rw [List.foldl_cons, ih, List.foldl_cons, ih (0 * 256 + c.toNat), List.length_cons, Nat.pow_succ]
    simp [Nat.add_mul, Nat.mul_assoc, Nat.mul_comm 256, Nat.add_assoc]

theorem Piece.of_append (a b : List Char) : Piece.of (a ++ b) = (Piece.of a).add (Piece.of b) := by
  unfold Piece.of Piece.add
  rw [List.length_append]
  congr 1
  unfold number; rw [List.foldl_append, number_from]; rfl

def quote (s : List Char) : List Char := '"' :: s ++ ['"']

mutual
/-- The tree without any space, as `json.dumps` with the separators `,` and `:` writes it. -/
def K.text : K → List Char
  | .null => ['n', 'u', 'l', 'l']
  | .num n => Nat.toDigits 10 n
  | .str s => quote (letters s)
  | .arr l => '[' :: textAll l ++ [']']
  | .obj l => '{' :: textMembers l ++ ['}']
def textAll : List K → List Char
  | [] => []
  | [k] => k.text
  | k :: l => k.text ++ ',' :: textAll l
def textMembers : List (Nat × K) → List Char
  | [] => []
  | [(n, k)] => quote (letters n) ++ ':' :: k.text
  | (n, k) :: l => quote (letters n) ++ ':' :: k.text ++ ',' :: textMembers l
end

/-- The number of `"name"`, by arithmetic on the number of the name. -/
def pieceName (s : Nat) : Piece := ((⟨34, 1⟩ : Piece).add (Piece.of (letters s))).add ⟨34, 1⟩

mutual
def K.piece : K → Piece
  | .null => ⟨1853189228, 4⟩
  | .num n => Piece.of (Nat.toDigits 10 n)
  | .str s => pieceName s
  | .arr l => ((⟨91, 1⟩ : Piece).add (pieceAll l)).add ⟨93, 1⟩
  | .obj l => ((⟨123, 1⟩ : Piece).add (pieceMembers l)).add ⟨125, 1⟩
def pieceAll : List K → Piece
  | [] => ⟨0, 0⟩
  | [k] => k.piece
  | k :: l => k.piece.add ((⟨44, 1⟩ : Piece).add (pieceAll l))
def pieceMembers : List (Nat × K) → Piece
  | [] => ⟨0, 0⟩
  | [(n, k)] => (pieceName n).add ((⟨58, 1⟩ : Piece).add k.piece)
  | (n, k) :: l => ((pieceName n).add ((⟨58, 1⟩ : Piece).add k.piece)).add ((⟨44, 1⟩ : Piece).add (pieceMembers l))
end

theorem Piece.of_cons (c : Char) (b : List Char) : Piece.of (c :: b) = (⟨c.toNat, 1⟩ : Piece).add (Piece.of b) := by
  rw [show c :: b = [c] ++ b from rfl, Piece.of_append]; congr 1; simp [Piece.of, number]

theorem pieceName_eq (s : Nat) : pieceName s = Piece.of (quote (letters s)) := by
  unfold pieceName quote; rw [Piece.of_append, Piece.of_cons]; rfl

mutual
theorem K.piece_eq : ∀ k : K, k.piece = Piece.of k.text
  | .null => rfl
  | .num _ => rfl
  | .str s => pieceName_eq s
  | .arr l => by rw [K.piece, K.text, pieceAll_eq l, Piece.of_append, Piece.of_cons]; rfl
  | .obj l => by rw [K.piece, K.text, pieceMembers_eq l, Piece.of_append, Piece.of_cons]; rfl
theorem pieceAll_eq : ∀ l : List K, pieceAll l = Piece.of (textAll l)
  | [] => rfl
  | [k] => K.piece_eq k
  | k :: k' :: l => by rw [pieceAll, textAll, K.piece_eq k, pieceAll_eq (k' :: l), Piece.of_append, Piece.of_cons]; all_goals first | rfl | (intro h; cases h)
theorem pieceMembers_eq : ∀ l : List (Nat × K), pieceMembers l = Piece.of (textMembers l)
  | [] => rfl
  | [(n, k)] => by rw [pieceMembers, textMembers, K.piece_eq k, pieceName_eq, Piece.of_append, Piece.of_cons]; rfl
  | (n, k) :: p :: l => by
    rw [pieceMembers, textMembers, K.piece_eq k, pieceName_eq, pieceMembers_eq (p :: l), Piece.of_append, Piece.of_append, Piece.of_cons, Piece.of_cons]
    all_goals first | rfl | (intro h; cases h)
end

/-! ## The tree is well formed -/

/-- Printable ASCII without quote and backslash. -/
def plain (n : Nat) : Bool := (letters n).all fun c => Nat.ble 32 c.toNat && Nat.blt c.toNat 127 && !Nat.beq c.toNat 34 && !Nat.beq c.toNat 92

def new (n : Nat) (l : List (Nat × K)) : Bool := l.all fun p => !Nat.beq n p.1

mutual
/-- At most d brackets inside each other, no member twice, plain names. -/
def K.good : Nat → K → Bool
  | _, .null => true
  | _, .num _ => true
  | _, .str s => plain s
  | d, .arr l => match d with | 0 => false | d + 1 => goodAll d l
  | d, .obj l => match d with | 0 => false | d + 1 => goodMembers d l
def goodAll : Nat → List K → Bool
  | _, [] => true
  | d, k :: l => k.good d && goodAll d l
def goodMembers : Nat → List (Nat × K) → Bool
  | _, [] => true
  | d, (n, k) :: l => plain n && new n l && k.good d && goodMembers d l
end

theorem plain_right {n : Nat} (h : plain n = true) : Plain (nm n) ∧ ∀ c ∈ letters n, c.toNat < 128 := by
  unfold plain at h
  rw [List.all_eq_true] at h
  refine ⟨fun c hc => ?_, fun c hc => ?_⟩
  · unfold nm at hc; rw [String.toList_ofList] at hc
    have := h c hc
    simp only [Bool.and_eq_true, Bool.not_eq_true', Nat.ble_eq, Nat.blt_eq] at this
    obtain ⟨⟨⟨h1, _⟩, h3⟩, h4⟩ := this
    exact ⟨by rintro rfl; revert h3; decide, by rintro rfl; revert h4; decide, h1⟩
  · have := h c hc
    simp only [Bool.and_eq_true, Bool.not_eq_true', Nat.ble_eq, Nat.blt_eq] at this
    omega

theorem _root_.LoomE4.Written.Blank.nil : Blank [] := by simp [Blank]

theorem new_right {n : Nat} {l : List (Nat × K)} (h : new n l = true) : nm n ∉ (decMembers l).map (·.1) := by
  rw [decMembers_eq]
  intro m
  obtain ⟨p, hp, e⟩ := List.mem_map.1 m
  obtain ⟨q, hq, rfl⟩ := List.mem_map.1 hp
  have := List.all_eq_true.1 h q hq
  rw [nm_inj.1 e] at this; simp at this

mutual
theorem K.text_right : ∀ (k : K) (d : Nat), k.good d = true → Text d k.dec k.text ∧ ∀ c ∈ k.text, c.toNat < 128
  | .null, _, _ => ⟨.null, by decide⟩
  | .num n, _, _ => ⟨.num n, fun c hc => by
      have : c.isDigit := Nat.isDigit_of_mem_toDigits (b := 10) (n := n) (by decide) (by decide) hc
      have := Char.isDigit_iff_toNat.1 this
      have : '9'.toNat = 57 := rfl
      omega⟩
  | .str s, _, h => by
    obtain ⟨h1, h2⟩ := plain_right h
    refine ⟨?_, fun c hc => ?_⟩
    · have := Text.str (k := ‹Nat›) h1
      unfold nm at this; rw [String.toList_ofList] at this; exact this
    · simp only [K.text, quote, List.cons_append, List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hc
      rcases hc with rfl | hc | rfl
      · decide
      · exact h2 c hc
      · decide
  | .arr l, 0, h => by cases h
  | .arr [], d + 1, _ => ⟨.arrEmpty .nil, by simp [K.text, textAll]⟩
  | .arr (k :: l), d + 1, h => by
    obtain ⟨h1, h2⟩ := textAll_right (k :: l) d h (by simp)
    refine ⟨.arr h1, fun c hc => ?_⟩
    simp only [K.text, List.cons_append, List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hc
    rcases hc with rfl | hc | rfl
    · decide
    · exact h2 c hc
    · decide
  | .obj l, 0, h => by cases h
  | .obj [], d + 1, _ => ⟨.objEmpty .nil, by simp [K.text, textMembers]⟩
  | .obj (k :: l), d + 1, h => by
    obtain ⟨h1, h2, h3⟩ := textMembers_right (k :: l) d h (by simp)
    refine ⟨.obj h1 h3, fun c hc => ?_⟩
    simp only [K.text, List.cons_append, List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hc
    rcases hc with rfl | hc | rfl
    · decide
    · exact h2 c hc
    · decide
theorem textAll_right : ∀ (l : List K) (d : Nat), goodAll d l = true → l ≠ [] → Items d (decAll l) (textAll l) ∧ ∀ c ∈ textAll l, c.toNat < 128
  | [], _, _, h => absurd rfl h
  | [k], d, h, _ => by
    simp only [goodAll, Bool.and_true] at h
    obtain ⟨h1, h2⟩ := K.text_right k d h
    exact ⟨by simpa [decAll, textAll] using Items.one .nil h1 .nil, h2⟩
  | k :: k' :: l, d, h, _ => by
    rw [goodAll, Bool.and_eq_true] at h
    obtain ⟨h1, h2⟩ := K.text_right k d h.1
    obtain ⟨h3, h4⟩ := textAll_right (k' :: l) d h.2 (by simp)
    refine ⟨by simpa [decAll, textAll] using Items.more .nil h1 .nil h3, fun c hc => ?_⟩
    rw [textAll] at hc
    · simp only [List.mem_append, List.mem_cons] at hc
      rcases hc with hc | rfl | hc
      · exact h2 c hc
      · decide
      · exact h4 c hc
    · simp
theorem textMembers_right : ∀ (l : List (Nat × K)) (d : Nat), goodMembers d l = true → l ≠ [] →
    Members d (decMembers l) (textMembers l) ∧ (∀ c ∈ textMembers l, c.toNat < 128) ∧ ((decMembers l).map (·.1)).Nodup
  | [], _, _, h => absurd rfl h
  | (n, k) :: l, d, h, _ => by
    simp only [goodMembers, Bool.and_eq_true] at h
    obtain ⟨⟨⟨hn, hnew⟩, hk⟩, hl⟩ := h
    obtain ⟨hp, ha⟩ := plain_right hn
    obtain ⟨h1, h2⟩ := K.text_right k d hk
    have hq : ∀ c ∈ quote (letters n), c.toNat < 128 := by
      intro c hc
      simp only [quote, List.cons_append, List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hc
      rcases hc with rfl | hc | rfl
      · decide
      · exact ha c hc
      · decide
    have ht : (nm n).toList = letters n := by unfold nm; rw [String.toList_ofList]
    match l, hl with
    | [], _ =>
      refine ⟨by simpa [decMembers, textMembers, ht, quote] using Members.one .nil hp .nil .nil h1 .nil, fun c hc => ?_, by simp [decMembers]⟩
      simp only [textMembers, List.mem_append, List.mem_cons] at hc
      rcases hc with hc | rfl | hc
      · exact hq c hc
      · decide
      · exact h2 c hc
    | p :: l, hl =>
      obtain ⟨h3, h4, h5⟩ := textMembers_right (p :: l) d hl (by simp)
      refine ⟨by simpa [decMembers, textMembers, ht, quote] using Members.more .nil hp .nil .nil h1 .nil h3, fun c hc => ?_, ?_⟩
      · rw [textMembers] at hc
        · simp only [List.mem_append, List.mem_cons] at hc
          rcases hc with (hc | rfl | hc) | rfl | hc
          · exact hq c hc
          · decide
          · exact h2 c hc
          · decide
          · exact h4 c hc
        · simp
      · rw [decMembers, List.map_cons, List.nodup_cons]; exact ⟨new_right hnew, h5⟩
end

/-! ## The bytes -/

def bytesIn : Nat → Nat → List UInt8 → List UInt8
  | 0, _, bs => bs
  | f + 1, n, bs => bytesIn f (n / 256) (UInt8.ofNat (n % 256) :: bs)
/-- **The file as a number**: `size` bytes, the digits of `value` to the base 256, the highest first. -/
def Piece.bytes (p : Piece) : ByteArray := ⟨(bytesIn p.size p.value []).toArray⟩

theorem bytesIn_length : ∀ f n bs, (bytesIn f n bs).length = f + bs.length
  | 0, _, _ => (Nat.zero_add _).symm
  | f + 1, n, bs => by rw [bytesIn, bytesIn_length f, List.length_cons]; omega
theorem Piece.bytes_size (p : Piece) : p.bytes.size = p.size := bytesIn_length p.size p.value []

theorem bytesIn_eq (cs : List Char) (h : ∀ c ∈ cs, c.toNat < 256) : ∀ bs, bytesIn cs.length (number cs) bs = cs.map (fun c => UInt8.ofNat c.toNat) ++ bs := by
  induction hl : cs.length generalizing cs with
  | zero => intro bs; rw [List.length_eq_zero_iff.1 hl]; rfl
  | succ n ih =>
    intro bs
    have ne : cs ≠ [] := by intro e; rw [e] at hl; cases hl
    obtain ⟨xs, c, rfl⟩ : ∃ xs c, cs = xs ++ [c] := ⟨cs.dropLast, cs.getLast ne, (List.dropLast_concat_getLast ne).symm⟩
    have hc := h c (by simp)
    have e : number (xs ++ [c]) = number xs * 256 + c.toNat := by unfold number; rw [List.foldl_append]; rfl
    rw [bytesIn, e, show (number xs * 256 + c.toNat) / 256 = number xs by omega, show (number xs * 256 + c.toNat) % 256 = c.toNat by omega,
      ih xs (fun d hd => h d (List.mem_append_left _ hd)) (by simpa using hl)]
    simp

theorem utf8_ascii (cs : List Char) (h : ∀ c ∈ cs, c.toNat < 128) : (String.ofList cs).toUTF8 = ⟨(cs.map fun c => UInt8.ofNat c.toNat).toArray⟩ := by
  show List.utf8Encode cs = _
  unfold List.utf8Encode
  have : cs.flatMap String.utf8EncodeChar = cs.map fun c => UInt8.ofNat c.toNat := by
    induction cs with
    | nil => rfl
    | cons c cs ih =>
      rw [List.flatMap_cons, ih fun d hd => h d (.tail _ hd), List.map_cons]
      have hc := h c (.head _)
      have : c.val.toNat ≤ 127 := Nat.le_of_lt_succ hc
      unfold String.utf8EncodeChar
      dsimp only
      rw [ite_eq_left this]
      rfl
  rw [this]
  apply ByteArray.ext
  simp

/-- THEOREM. A tree that is well formed is what the file with this number says. -/
theorem file_right {k : K} (h : k.good 64 = true) : File k.piece.bytes k.dec := by
  obtain ⟨h1, h2⟩ := K.text_right k 64 h
  refine ⟨String.ofList k.text, [], k.text, [], ?_, by simp, .nil, h1, .nil⟩
  rw [utf8_ascii _ h2, K.piece_eq]
  unfold Piece.of Piece.bytes
  rw [bytesIn_eq _ fun c hc => Nat.lt_trans (h2 c hc) (by decide), List.append_nil]

end LoomE4.Written.Coded
