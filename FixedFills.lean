import Lean

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

/-!
# Fixed fills at three inputs

This file states and checks the finite Cycle 2 result.  A truth table is an
eight-bit number.  Its bit at `row` is the output on that row.  The five free
wires are false, true, and the three input columns.  A gate may use any of the
16 binary Boolean functions, with either available wire in either input.

The theorem at the end is only about this finite model.  It is not a result
about the asymptotic P versus NP problem.
-/

namespace FixedFills

/-- An eight-row Boolean truth table. -/
abbrev Table := Fin 256

/-- Pack the first eight values of a Boolean row function into a table. -/
def pack (p : Nat -> Bool) : Table :=
  let value := (List.range 8).foldl
    (fun acc row => if p row then acc + 2 ^ row else acc) 0
  ⟨value % 256, Nat.mod_lt _ (by decide)⟩

/-- Apply binary Boolean function `gate` to two truth tables row by row.
`gate` is itself a four-bit truth table, indexed by `2 * left + right`. -/
def evalGate (gate : Nat) (left right : Table) : Table :=
  let x := left.val
  let y := right.val
  let x0 := 255 - x
  let y0 := 255 - y
  let mask index rows := if gate.testBit index then rows else 0
  let output :=
    mask 0 (x0 &&& y0) ||| mask 1 (x0 &&& y) ||| mask 2 (x &&& y0) ||| mask 3 (x &&& y)
  ⟨output % 256, Nat.mod_lt _ (by decide)⟩

/-- False, true, and the three input columns in lexicographic row order. -/
def freeWires : List Table := [0, 255, 240, 204, 170]

/-- Does one gate over `wires` compute `target`?  Ordered, repeated inputs are
included.  This is a comprehensive enumeration of the full binary basis. -/
def oneGateFrom (wires : List Table) (target : Table) : Bool :=
  wires.any fun left =>
    wires.any fun right =>
      (List.range 16).any fun gate => evalGate gate left right == target

/-- All outputs of one gate over the free wires.  Duplicates are removed only
to make the subsequent exhaustive two-gate check smaller. -/
def oneGateOutputs : List Table :=
  (freeWires.bind fun left =>
    freeWires.bind fun right =>
      (List.range 16).map fun gate => evalGate gate left right).eraseDups

/-- Circuit size at most one, with free constants and input wires. -/
def atMostOneGate (target : Table) : Bool :=
  freeWires.contains target || oneGateFrom freeWires target

/-- Circuit size at most two.  The output gate can use the first gate and all
free wires.  If the first gate is unused, `atMostOneGate` covers the circuit. -/
def atMostTwoGates (target : Table) : Bool :=
  atMostOneGate target ||
    (oneGateOutputs.any fun first =>
      (first :: freeWires).any fun other =>
        (List.range 16).any fun gate =>
          evalGate gate first other == target || evalGate gate other first == target)

structure Candidate where
  care : Table
  ones : Table
  completion : Table
deriving DecidableEq, Repr

/-- Two witness templates from the Cycle 2 CSV. They both leave only row
`111` unspecified. `care` marks specified rows and `ones` gives their values. -/
def candidate (i : Fin 2) : Candidate :=
  if i.val = 0
  then ⟨127, 124, 252⟩  -- 0011111?, completion 00111111
  else ⟨127, 60, 60⟩    -- 0011110?, completion 00111100

/-- The completion agrees with every specified row of the partial table. -/
def agreesOnCare (c : Candidate) : Bool :=
  (List.range 8).all fun row =>
    !c.care.val.testBit row ||
      (c.completion.val.testBit row == c.ones.val.testBit row)

/-- Bits outside the care mask are not represented as specified ones. -/
def partialEncodingWellFormed (c : Candidate) : Bool :=
  (List.range 8).all fun row =>
    c.care.val.testBit row || !c.ones.val.testBit row

/-- This candidate partial table is in the finite YES promise. -/
def partialYES (c : Candidate) : Bool :=
  partialEncodingWellFormed c && agreesOnCare c && atMostOneGate c.completion

/-- Fill every unspecified row from `fill`; specified rows retain `ones`. -/
def applyFixedFill (fill : Table) (c : Candidate) : Table :=
  pack fun row =>
    if c.care.val.testBit row
    then c.ones.val.testBit row
    else fill.val.testBit row

/-- The two filled outputs for the two templates. -/
def hardTables : List Table := [124, 188]

def isHardWitness (table : Table) : Bool := hardTables.contains table

/-- Check all values of `Fin n` from the largest to the smallest. -/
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

/-- The last fill bit is the only one that reaches either partial table. -/
def selectCandidate (fill : Table) : Fin 2 :=
  if fill.val.testBit 7 then 1 else 0

/-- Every listed candidate really is a partial YES instance.  `decide` reduces
the definitions in the kernel; it does not use `native_decide` or an axiom. -/
theorem candidatesArePartialYES :
    ∀ i : Fin 2, partialYES (candidate i) = true := by
  exact allFin_sound 2 (fun i => partialYES (candidate i)) (by decide)

/-- The two templates cover all 256 fixed fill patterns. -/
theorem candidateCoverage :
    ∀ fill : Table,
      isHardWitness (applyFixedFill fill (candidate (selectCandidate fill))) = true := by
  exact allFin_sound 256
    (fun fill => isHardWitness (applyFixedFill fill (candidate (selectCandidate fill)))) (by decide)

/-- Exhaustive circuit enumeration rejects both hard tables. The check
short-circuits for the other 254 tables during kernel reduction. -/
theorem hardWitnessesNeedMoreThanTwoGates :
    ∀ table : Table,
      isHardWitness table = true -> atMostTwoGates table = false := by
  intro table hard
  have tested := allFin_sound 256
    (fun table => !isHardWitness table || !atMostTwoGates table) (by decide) table
  change ((!isHardWitness table) || (!atMostTwoGates table)) = true at tested
  rw [hard] at tested
  cases h : atMostTwoGates table with
  | false => rfl
  | true => rw [h] at tested; cases tested

/-- Every fixed eight-bit fill has a partial YES table that it sends to a
complete table needing more than two gates in this finite model. -/
theorem everyFixedFillFails (fill : Table) :
    ∃ c : Candidate,
      partialYES c = true /\
      atMostTwoGates (applyFixedFill fill c) = false := by
  refine ⟨candidate (selectCandidate fill), candidatesArePartialYES _, ?_⟩
  exact hardWitnessesNeedMoreThanTwoGates _ (candidateCoverage fill)

#print axioms everyFixedFillFails

end FixedFills
