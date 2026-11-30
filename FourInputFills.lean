import Lean

/-!
# One changed row at four inputs

The circuit model has four Boolean inputs, free constant and input wires,
one output, and all binary Boolean gates. The declarations concern this
fixed model for budgets of one and two gates.
-/

namespace FourInputFills

inductive Input where
  | a | b | c | d
  deriving DecidableEq

structure Row where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  deriving DecidableEq

def Row.read (row : Row) : Input → Bool
  | .a => row.a
  | .b => row.b
  | .c => row.c
  | .d => row.d

def Row.flip (row : Row) : Input → Row
  | .a => { row with a := !row.a }
  | .b => { row with b := !row.b }
  | .c => { row with c := !row.c }
  | .d => { row with d := !row.d }

private theorem not_self (b : Bool) : (!b) ≠ b := by
  cases b <;> decide

private theorem flip_read_same (row : Row) (x : Input) :
    (row.flip x).read x = !(row.read x) := by
  cases x <;> rfl

private theorem flip_read_other (row : Row) (x y : Input) (different : x ≠ y) :
    (row.flip x).read y = row.read y := by
  cases x <;> cases y <;> first | rfl | exact False.elim (different rfl)

private theorem flip_ne (row : Row) (x : Input) : row.flip x ≠ row := by
  intro same
  have equal := congrArg (fun r : Row => r.read x) same
  change (row.flip x).read x = row.read x at equal
  rw [flip_read_same] at equal
  exact not_self _ equal

private theorem double_flip_ne (row : Row) (x y : Input) (different : x ≠ y) :
    (row.flip x).flip y ≠ row := by
  intro same
  have equal := congrArg (fun r : Row => r.read x) same
  change ((row.flip x).flip y).read x = row.read x at equal
  rw [flip_read_other _ _ _ (Ne.symm different), flip_read_same] at equal
  exact not_self _ equal

private theorem flip_commutes (row : Row) (x y : Input) (different : x ≠ y) :
    (row.flip x).flip y = (row.flip y).flip x := by
  cases row <;> cases x <;> cases y <;> first | rfl | exact False.elim (different rfl)

inductive Wire where
  | constant (value : Bool)
  | input (position : Input)

def Wire.eval (wire : Wire) (row : Row) : Bool :=
  match wire with
  | .constant value => value
  | .input position => row.read position

-- Treating one input as occupied by a constant only weakens the support bound.
def Wire.tag : Wire → Input
  | .constant _ => .a
  | .input position => position

private theorem wire_ignores (wire : Wire) (x : Input) (unused : x ≠ wire.tag) (row : Row) :
    wire.eval (row.flip x) = wire.eval row := by
  cases wire with
  | constant => rfl
  | input position => exact flip_read_other row x position unused

abbrev Gate := Bool → Bool → Bool

inductive AtMostOne where
  | free (wire : Wire)
  | gate (op : Gate) (left right : Wire)

def AtMostOne.eval (circuit : AtMostOne) (row : Row) : Bool :=
  match circuit with
  | .free wire => wire.eval row
  | .gate op left right => op (left.eval row) (right.eval row)

inductive AtMostTwo where
  | small (circuit : AtMostOne)
  | linked (first second : Gate) (left right spare : Wire)

def AtMostTwo.eval (circuit : AtMostTwo) (row : Row) : Bool :=
  match circuit with
  | .small smaller => smaller.eval row
  | .linked first second left right spare =>
      second (first (left.eval row) (right.eval row)) (spare.eval row)

inductive Source where
  | direct (wire : Wire)
  | prior

def Source.eval (source : Source) (value : Bool) (row : Row) : Bool :=
  match source with
  | .direct wire => wire.eval row
  | .prior => value

/-- Normalize every way for the second gate to use free wires or the first gate.
Swapping or duplicating the first gate's output is absorbed into the gate. -/
def normalize (first second : Gate) (left right : Wire) : Source → Source → AtMostTwo
  | .direct a, .direct b => .small (.gate second a b)
  | .prior, .direct b => .linked first second left right b
  | .direct a, .prior => .linked first (fun previous spare => second spare previous) left right a
  | .prior, .prior => .linked first (fun previous _ => second previous previous) left right left

theorem normalize_correct (first second : Gate) (left right : Wire)
    (a b : Source) (row : Row) :
    let previous := first (left.eval row) (right.eval row)
    (normalize first second left right a b).eval row =
      second (a.eval previous row) (b.eval previous row) := by
  cases a <;> cases b <;> rfl

/-- There is an input distinct from any three selected inputs. -/
def absent (x y z : Input) : Input :=
  if Input.a ≠ x ∧ Input.a ≠ y ∧ Input.a ≠ z then .a
  else if Input.b ≠ x ∧ Input.b ≠ y ∧ Input.b ≠ z then .b
  else if Input.c ≠ x ∧ Input.c ≠ y ∧ Input.c ≠ z then .c
  else .d

private theorem absent_distinct (x y z : Input) :
    absent x y z ≠ x ∧ absent x y z ≠ y ∧ absent x y z ≠ z := by
  cases x <;> cases y <;> cases z <;> decide

private theorem small_ignores (circuit : AtMostOne) (x : Input) :
    ∃ y : Input, y ≠ x ∧ ∀ row, circuit.eval (row.flip y) = circuit.eval row := by
  cases circuit with
  | free wire =>
    let y := absent wire.tag wire.tag x
    have h := absent_distinct wire.tag wire.tag x
    exact ⟨y, h.2.2, fun row => wire_ignores wire y h.1 row⟩
  | gate op left right =>
    let y := absent left.tag right.tag x
    have h := absent_distinct left.tag right.tag x
    refine ⟨y, h.2.2, fun row => ?_⟩
    change op (left.eval (row.flip y)) (right.eval (row.flip y)) = op (left.eval row) (right.eval row)
    rw [wire_ignores left y h.1, wire_ignores right y h.2.1]

private theorem two_ignores (circuit : AtMostTwo) :
    ∃ x : Input, ∀ row, circuit.eval (row.flip x) = circuit.eval row := by
  cases circuit with
  | small easy =>
    obtain ⟨x, _, same⟩ := small_ignores easy Input.a
    exact ⟨x, same⟩
  | linked first second left right spare =>
    let x := absent left.tag right.tag spare.tag
    have h := absent_distinct left.tag right.tag spare.tag
    refine ⟨x, fun row => ?_⟩
    change second (first (left.eval (row.flip x)) (right.eval (row.flip x))) (spare.eval (row.flip x)) =
      second (first (left.eval row) (right.eval row)) (spare.eval row)
    rw [wire_ignores left x h.1, wire_ignores right x h.2.1, wire_ignores spare x h.2.2]

def flipOnly (missing : Row) (base : Row → Bool) (row : Row) : Bool :=
  if row = missing then !base row else base row

/-- Changing one row of a table with at most one gate gives a table outside
the two-gate budget. The changed row and the easy circuit are arbitrary. -/
theorem oneRowChangeExceedsTwo (easy : AtMostOne) (missing : Row) :
    ¬ ∃ hard : AtMostTwo, ∀ row, hard.eval row = flipOnly missing easy.eval row := by
  rintro ⟨hard, computes⟩
  obtain ⟨x, hardIgnores⟩ := two_ignores hard
  obtain ⟨y, yNeX, easyIgnores⟩ := small_ignores easy x
  have xNeY := Ne.symm yNeX
  have agree (row : Row) (different : row ≠ missing) : hard.eval row = easy.eval row := by
    rw [computes, flipOnly, if_neg different]
  have across : easy.eval (missing.flip x) = easy.eval missing := calc
    _ = easy.eval ((missing.flip x).flip y) := (easyIgnores _).symm
    _ = hard.eval ((missing.flip x).flip y) := (agree _ (double_flip_ne missing x y xNeY)).symm
    _ = hard.eval ((missing.flip y).flip x) := congrArg hard.eval (flip_commutes missing x y xNeY)
    _ = hard.eval (missing.flip y) := hardIgnores _
    _ = easy.eval (missing.flip y) := agree _ (flip_ne missing y)
    _ = easy.eval missing := easyIgnores _
  have conflict := hardIgnores missing
  rw [agree _ (flip_ne missing x), across, computes missing, flipOnly, if_pos rfl] at conflict
  exact not_self _ conflict.symm

def fillSingle (missing : Row) (fill base : Row → Bool) (row : Row) : Bool :=
  if row = missing then fill row else base row

/-- At every possible missing row, two partial tables suffice to defeat every
fixed fill. Choose the constant easy completion opposite the fill bit there. -/
theorem everyFixedFillFailsAtEveryRow (fill : Row → Bool) (missing : Row) :
    ∃ easy : AtMostOne,
      ¬ ∃ hard : AtMostTwo, ∀ row, hard.eval row = fillSingle missing fill easy.eval row := by
  let easy := AtMostOne.free (.constant (!(fill missing)))
  refine ⟨easy, ?_⟩
  rintro ⟨hard, computes⟩
  apply oneRowChangeExceedsTwo easy missing
  refine ⟨hard, fun row => ?_⟩
  rw [computes]
  by_cases same : row = missing
  · subst row
    calc
      fillSingle missing fill easy.eval missing = fill missing := if_pos rfl
      _ = !(easy.eval missing) := by
        change fill missing = !(!(fill missing))
        cases fill missing <;> rfl
      _ = flipOnly missing easy.eval missing := (if_pos rfl).symm
  · exact (if_neg same).trans (if_neg same).symm

#print axioms normalize_correct
#print axioms oneRowChangeExceedsTwo
#print axioms everyFixedFillFailsAtEveryRow

end FourInputFills
