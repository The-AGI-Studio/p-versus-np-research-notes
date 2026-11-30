import Lean

namespace SafeFillWitnesses

structure Gate where
  left : Nat
  right : Nat
  operation : Nat

structure Circuit where
  gates : List Gate
  output : Nat

structure Example where
  word : Nat
  safeMask : Nat
  admissible : Circuit
  fills : List (Option Circuit)

def base : List Nat := [0, 65535, 65280, 61680, 52428, 43690]

-- Bit i of the operation is its answer on the pair with code i.
def applyGate (left right operation : Nat) : Nat :=
  (List.range 16).foldl (fun result row =>
    let code := (if left.testBit row then 2 else 0) + (if right.testBit row then 1 else 0)
    if operation.testBit code then result + (1 <<< row) else result) 0

def appendGate (wires : List Nat) (gate : Gate) : Option (List Nat) := do
  if gate.operation ≥ 16 then none
  else
    let left ← wires.get? gate.left
    let right ← wires.get? gate.right
    pure (wires ++ [applyGate left right gate.operation])

def eval (budget : Nat) (c : Circuit) : Option Nat := do
  if c.gates.length > budget then none
  else
    let wires ← c.gates.foldlM appendGate base
    wires.get? c.output

def fillCodes : List Nat := [0, 1, 2, 3, 4, 5, 6, 7]

def completion (word fill : Nat) : Nat :=
  word ||| ((fill &&& 3) ||| ((fill &&& 4) <<< 4))

def checkAdmissible (e : Example) : Bool :=
  match eval 2 e.admissible with
  | none => false
  | some value => (value &&& 65468) == e.word

def checkFill (e : Example) (fill : Nat) : Bool :=
  if e.safeMask.testBit fill then
    match e.fills.get? fill with
    | some (some c) => eval 3 c == some (completion e.word fill)
    | _ => false
  else true

def checkExample (e : Example) : Bool :=
  checkAdmissible e && fillCodes.all (checkFill e)

theorem admissibleWitness (e : Example) (valid : checkAdmissible e = true) :
    ∃ value, eval 2 e.admissible = some value ∧ value &&& 65468 = e.word := by
  cases result : eval 2 e.admissible with
  | none => simp [checkAdmissible, result] at valid
  | some value =>
    exact ⟨value, rfl, (beq_iff_eq _ _).mp (by simpa [checkAdmissible, result] using valid)⟩

theorem safeWitness (e : Example) (fill : Nat) (valid : checkFill e fill = true)
    (label : e.safeMask.testBit fill = true) :
    ∃ circuit, eval 3 circuit = some (completion e.word fill) := by
  cases found : e.fills.get? fill with
  | none => simp [checkFill, label, found] at valid
  | some witness =>
    cases witness with
    | none => simp [checkFill, label, found] at valid
    | some circuit =>
      exact ⟨circuit, (beq_iff_eq _ _).mp (by simpa only [checkFill, label, if_true, found] using valid)⟩

theorem certifiedTables (examples : List Example) (checked : examples.all checkExample = true) :
    ∀ e ∈ examples, ∃ value, eval 2 e.admissible = some value ∧
      value &&& 65468 = e.word := by
  intro e member
  have verified := List.all_eq_true.mp checked e member
  exact admissibleWitness e ((Bool.and_eq_true _ _).mp verified).1

theorem certifiedFills (examples : List Example) (checked : examples.all checkExample = true) :
    ∀ e ∈ examples, ∀ fill ∈ fillCodes, e.safeMask.testBit fill = true →
      ∃ circuit, eval 3 circuit = some (completion e.word fill) := by
  intro e member fill known label
  have verified := List.all_eq_true.mp checked e member
  exact safeWitness e fill (List.all_eq_true.mp ((Bool.and_eq_true _ _).mp verified).2 fill known) label

end SafeFillWitnesses
