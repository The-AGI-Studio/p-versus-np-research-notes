import Lean

/-!
The checker uses one bit per labelled partial table. A row mask has a set
bit where that row answers one. A rejection mask has a set bit where a
particular fill is unsafe.
-/

namespace KernelProbeTraces

structure Model where
  rows : List Nat
  rejections : List Nat

abbrev Example := Nat × Nat

def pack (selected : Example → Bool) : List Example → Nat
  | [] => 0
  | entry :: rest => (if selected entry then 1 else 0) + 2 * pack selected rest

def encode (rows : List Nat) (examples : List Example) : Model :=
  ⟨rows.map (fun row => pack (fun entry => entry.1.testBit row) examples),
   (List.range 8).map (fun fill => pack (fun entry => !entry.2.testBit fill) examples)⟩

inductive Tree where
  | fill : Nat → Tree
  | probe : Nat → Tree → Tree → Tree

def Tree.depth : Tree → Nat
  | .fill _ => 0
  | .probe _ zero one => (max zero.depth one.depth).succ

def Tree.eval : Tree → Nat → Nat
  | .fill mask, _ => mask
  | .probe column zero one, i =>
    if column.testBit i then one.eval i else zero.eval i

def Tree.Allowed (p : Model) : Tree → Prop
  | .fill mask => mask ∈ p.rejections
  | .probe column zero one => column ∈ p.rows ∧ zero.Allowed p ∧ one.Allowed p

def Works (tree : Tree) (s : Nat) : Prop :=
  ∀ i, s.testBit i = true → (tree.eval i).testBit i = false

def split (s col : Nat) (bit : Bool) : Nat :=
  if bit then s &&& col else s ^^^ (s &&& col)

theorem splitBit (s col i : Nat) (bit : Bool) :
    (split s col bit).testBit i = (s.testBit i && decide (col.testBit i = bit)) := by
  cases bit <;> cases hs : s.testBit i <;> cases hc : col.testBit i <;>
    simp [split, Nat.testBit_and, Nat.testBit_xor, hs, hc]

def noFill (p : Model) (s : Nat) : Bool :=
  p.rejections.all (fun f => decide ((s &&& f) ≠ 0))

def Step (previous : Nat → Prop) (s col : Nat) : Prop :=
  split s col true = 0 ∨ split s col false = 0 ∨
    ∃ bit : Bool, previous (split s col bit)

def Replies (previous : Nat → Prop) (s : Nat) : List Nat → Prop
  | [] => True
  | col :: cols => Step previous s col ∧ Replies previous s cols

theorem hasReply (previous : Nat → Prop) (s col : Nat) (cols : List Nat)
    (moves : Replies previous s cols) (allowed : col ∈ cols) : Step previous s col := by
  induction cols with
  | nil => cases allowed
  | cons first rest ih =>
    rcases List.mem_cons.mp allowed with equal | inRest
    · subst first
      exact moves.1
    · exact ih moves.2 inRest

def Recorded (p : Model) : Nat → Nat → Prop
  | 0, s => noFill p s = true
  | n + 1, s => noFill p s = true ∧ Replies (Recorded p n) s p.rows

theorem record (p : Model) (n s : Nat) (no : noFill p s = true)
    (replies : Replies (Recorded p n) s p.rows) : Recorded p (n + 1) s :=
  ⟨no, replies⟩

theorem blockedFill (p : Model) (n s : Nat) (cert : Recorded p n s) :
    noFill p s = true := by
  cases n with
  | zero => exact cert
  | succ _ => exact cert.1

theorem otherBit (s col i : Nat) (bit : Bool)
    (empty : split s col bit = 0) (active : s.testBit i = true) :
    col.testBit i = !bit := by
  have zero := congrArg (fun k : Nat => k.testBit i) empty
  change (split s col bit).testBit i = (0 : Nat).testBit i at zero
  have zeroBit : (0 : Nat).testBit i = false := by simp
  rw [zeroBit, splitBit, active] at zero
  cases bit <;> cases value : col.testBit i <;> simp_all

private theorem andParts (a b : Bool) (ok : (a && b) = true) : a = true ∧ b = true := by
  cases a <;> cases b <;> cases ok <;> exact ⟨rfl, rfl⟩

private theorem worksOnChild (s col : Nat) (bit : Bool) (zero one : Tree)
    (correct : Works (.probe col zero one) s) :
    Works (if bit then one else zero) (split s col bit) := by
  intro i active
  have bits := active
  rw [splitBit] at bits
  obtain ⟨present, direction⟩ := andParts _ _ bits
  have run := correct i present
  cases bit <;> simpa [Tree.eval, of_decide_eq_true direction] using run

/-- The recorded local decisions exclude every permitted tree at the budget,
including trees that waste a probe on a constant or repeated row. -/
theorem recordedRulesOut (p : Model) (tree : Tree) :
    ∀ n s, tree.depth ≤ n → tree.Allowed p → Recorded p n s → ¬ Works tree s := by
  induction tree with
  | fill forbidden =>
    intro n s _ permitted cert works
    have h : (s &&& forbidden) ≠ 0 := of_decide_eq_true
      (List.all_eq_true.mp (blockedFill p n s cert) forbidden permitted)
    apply h
    apply Nat.eq_of_testBit_eq
    intro i
    cases hb : s.testBit i with
    | false => simp [Nat.testBit_and, hb]
    | true => simpa [Nat.testBit_and, hb] using works i hb
  | probe col zero one zeroIH oneIH =>
    intro n s bound allowed cert works
    cases n with
    | zero => exact False.elim (Nat.not_succ_le_zero _ bound)
    | succ n =>
      have depths := Nat.le_of_succ_le_succ bound
      have z := Nat.le_trans (Nat.le_max_left _ _) depths
      have o := Nat.le_trans (Nat.le_max_right _ _) depths
      obtain empty | empty | ⟨bit, next⟩ := hasReply _ _ _ _ cert.2 allowed.1
      · apply zeroIH (n + 1) s (Nat.le_trans z (Nat.le_succ n)) allowed.2.1 cert
        intro i active
        simpa [Tree.eval, otherBit s col i true empty active] using works i active
      · apply oneIH (n + 1) s (Nat.le_trans o (Nat.le_succ n)) allowed.2.2 cert
        intro i active
        simpa [Tree.eval, otherBit s col i false empty active] using works i active
      · have child := worksOnChild s col bit zero one works
        cases bit
        · exact zeroIH n _ z allowed.2.1 next child
        · exact oneIH n _ o allowed.2.2 next child

theorem takeZero {prev s col next} (same : split s col false = next)
    (child : prev next) : Step prev s col := by
  rw [← same] at child
  exact .inr (.inr ⟨false, child⟩)

theorem takeOne {prev s col next} (same : split s col true = next)
    (child : prev next) : Step prev s col := by
  rw [← same] at child
  exact .inr (.inr ⟨true, child⟩)

theorem onlyZero {prev s col} (empty : split s col true = 0) : Step prev s col :=
  .inl empty

theorem onlyOne {prev s col} (empty : split s col false = 0) : Step prev s col :=
  .inr (.inl empty)

#print axioms recordedRulesOut

end KernelProbeTraces
