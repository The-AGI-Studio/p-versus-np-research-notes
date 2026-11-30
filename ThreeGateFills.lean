import Lean

/-!
# Four-input truth tables at the three-gate budget

The sixteen row bits are packed in a natural number with the first row in
the least significant position. A gate can use any binary Boolean function.
The input wires and the two constant wires are free.
-/

namespace ThreeGateFills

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

/-- Row zero alone is changed from false to true. Its output mask is one. -/
def changeFirstFromZero : Nat := 1

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
/-- A surviving one-row change has exact size three. The circuit uses
two NOR gates followed by an AND gate. -/
theorem firstChangeUsesExactlyThree :
    changeFirstFromZero = fillFirst 0 true ∧
    atMostTwoGates 0 = true ∧
    atMostTwoGates changeFirstFromZero = false ∧
    atMostThreeGates changeFirstFromZero = true ∧
    applyGate 8 (applyGate 1 inputA inputB) (applyGate 1 inputC inputD) =
      changeFirstFromZero := by
  exact ⟨by decide, by decide, by decide, by decide, by decide⟩

def easyWitness (fill : Bool) : Nat :=
  if fill then 60 else 63

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
theorem fixedFillWitnesses (fill : Bool) :
    atMostTwoGates (easyWitness fill) = true ∧
    atMostThreeGates (fillFirst (easyWitness fill) fill) = false := by
  cases fill <;> decide

/-- An arbitrary sixteen-row pattern can use only its first bit when the
first row is the sole missing row. The other bits never enter the fill. -/
theorem everyFixedFillHasAWitness (fill : Fin 65536) :
    ∃ easy, atMostTwoGates easy = true ∧
      atMostThreeGates (fillFirst easy (fill.val.testBit 0)) = false :=
  ⟨easyWitness (fill.val.testBit 0), fixedFillWitnesses (fill.val.testBit 0)⟩

#print axioms firstChangeUsesExactlyThree
#print axioms everyFixedFillHasAWitness

end ThreeGateFills
