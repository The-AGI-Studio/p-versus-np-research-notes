import Lean

/-!
# One inspected row at the two/three-gate budget

The circuit predicates and packed table convention are the same as in
ThreeGateFills.lean. They are included here so Lean can check this file
directly from a fresh checkout without building an import first.
-/


namespace OneProbeFills

def allRows : Nat := 65535
def inputA : Nat := 65280
def inputB : Nat := 61680
def inputC : Nat := 52428
def inputD : Nat := 43690

def freeWires : List Nat := [0, allRows, inputA, inputB, inputC, inputD]
def gates : List Nat := List.range 16

def applyGate (gate left right : Nat) : Nat :=
  let notLeft := allRows ^^^ left
  let notRight := allRows ^^^ right
  let select (i rows : Nat) := if gate.testBit i then rows else 0
  select 0 (notLeft &&& notRight) ||| select 1 (notLeft &&& right) |||
    select 2 (left &&& notRight) ||| select 3 (left &&& right)

def oneGateTables : List Nat :=
  (freeWires.bind fun left =>
    freeWires.bind fun right =>
      gates.map fun gate => applyGate gate left right).eraseDups

/-- An output gate exists exactly when the target is constant on each
class of rows having the same pair of wire values. Empty classes are allowed. -/
def canCombine (target left right : Nat) : Bool :=
  let notTarget := allRows ^^^ target
  let notLeft := allRows ^^^ left
  let notRight := allRows ^^^ right
  let uniform (rows : Nat) := (rows &&& target) == 0 || (rows &&& notTarget) == 0
  uniform (notLeft &&& notRight) && uniform (notLeft &&& right) &&
    uniform (left &&& notRight) && uniform (left &&& right)

def atMostTwoGates (target : Nat) : Bool :=
  oneGateTables.contains target ||
    (oneGateTables.any fun first => freeWires.any fun wire => canCombine target first wire)

/-- Include earlier outputs, then classify the uses of gate two.

If gate two uses only free wires, both earlier outputs are one-gate
tables. If it uses gate one and a free wire, construct its table and allow
the last gate to pair it with gate one or any free wire. Using the same wire
in both slots gives a unary operation. Constants and unary operations on a
gate's output can be absorbed in its truth table, or implemented by ignoring a
free wire. The two input orders are covered by the full binary basis. -/
def atMostThreeGates (target : Nat) : Bool :=
  atMostTwoGates target ||
    (oneGateTables.any fun first =>
      (oneGateTables.any fun second => canCombine target first second) ||
      (freeWires.any fun wire =>
        gates.any fun gate =>
          let second := applyGate gate first wire
          canCombine target first second ||
            (freeWires.any fun other => canCombine target other second)))

/-- Keep rows 1 to 15 and replace the low row bit. -/
def fillFirst (easy : Nat) (fill : Bool) : Nat :=
  (easy &&& 65534) ||| (if fill then 1 else 0)

/-- Check every value of the finite index type, largest first. -/
def allFin : (n : Nat) → (Fin n → Bool) → Bool
  | 0, _ => true
  | n + 1, test =>
      test ⟨n, Nat.lt_succ_self n⟩ &&
        allFin n (fun i => test ⟨i.val, Nat.lt_trans i.isLt (Nat.lt_succ_self n)⟩)

private theorem and_true_parts (a b : Bool) (h : (a && b) = true) : a = true ∧ b = true := by
  cases a <;> cases b <;> cases h <;> exact ⟨rfl, rfl⟩

theorem allFin_sound (n : Nat) (test : Fin n → Bool) :
    allFin n test = true → ∀ i, test i = true := by
  induction n with
  | zero =>
    intro _ i
    exact False.elim (Nat.not_lt_zero _ i.isLt)
  | succ n ih =>
    intro h i
    let lifted := fun j : Fin n => test ⟨j.val, Nat.lt_trans j.isLt (Nat.lt_succ_self n)⟩
    change (test ⟨n, Nat.lt_succ_self n⟩ && allFin n lifted) = true at h
    have checks := and_true_parts _ _ h
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ i.isLt) with hlt | heq
    · exact ih lifted checks.2 ⟨i.val, hlt⟩
    · have same : i = ⟨n, Nat.lt_succ_self n⟩ := Fin.ext heq
      cases same
      exact checks.1

/-- The known rows have indices 1 to 15. The finite index is zero-based. -/
def observe (table : Nat) (probe : Fin 15) : Bool :=
  table.testBit (probe.val + 1)

/-- A completion that requires a zero fill is chosen to agree with 63
at the specified probe. Probe row one needs a different completion. -/
def zeroWitness (probe : Fin 15) : Nat :=
  if probe.val = 0 then 90 else 60

theorem observedBitsAgree (probe : Fin 15) :
    observe 63 probe = observe (zeroWitness probe) probe := by
  have checked := allFin_sound 15
    (fun i => decide (observe 63 i = observe (zeroWitness i) i)) (by decide) probe
  exact of_decide_eq_true checked

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
theorem requiresOne :
    atMostTwoGates 63 = true ∧ atMostThreeGates (fillFirst 63 false) = false :=
  ⟨by decide, by decide⟩

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
theorem requiresZeroAt60 :
    atMostTwoGates 60 = true ∧ atMostThreeGates (fillFirst 60 true) = false :=
  ⟨by decide, by decide⟩

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
theorem requiresZeroAt90 :
    atMostTwoGates 90 = true ∧ atMostThreeGates (fillFirst 90 true) = false :=
  ⟨by decide, by decide⟩

theorem requiresZero (probe : Fin 15) :
    atMostTwoGates (zeroWitness probe) = true ∧
      atMostThreeGates (fillFirst (zeroWitness probe) true) = false := by
  by_cases h : probe.val = 0
  · simpa only [zeroWitness, h, if_true] using requiresZeroAt90
  · simpa only [zeroWitness, h, if_false] using requiresZeroAt60

/-- Every fixed known row and every Boolean function of its bit has a
counterexample with a completion within two gates and a chosen fill above three. -/
theorem noFixedOneRowRule (probe : Fin 15) (rule : Bool → Bool) :
    ∃ easy : Nat, atMostTwoGates easy = true ∧
      atMostThreeGates (fillFirst easy (rule (observe easy probe))) = false := by
  cases selected : rule (observe 63 probe) with
  | false =>
    exact ⟨63, requiresOne.1, by rw [selected]; exact requiresOne.2⟩
  | true =>
    refine ⟨zeroWitness probe, (requiresZero probe).1, ?_⟩
    rw [← observedBitsAgree probe, selected]
    exact (requiresZero probe).2

#print axioms observedBitsAgree
#print axioms noFixedOneRowRule

end OneProbeFills
