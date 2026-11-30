import Lean

namespace ThreeGateExclusion

def widthMask : Nat := 65535
def base : List Nat := [0, 65535, 65280, 61680, 52428, 43690]
def operations : List Nat := [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]

def cell (a b : Nat) (x y : Bool) : Nat :=
  widthMask &&& (if x then a else widthMask ^^^ a) &&&
    (if y then b else widthMask ^^^ b)

def choose (enabled : Bool) (word : Nat) : Nat := if enabled then word else 0

def gate (a b op : Nat) : Nat :=
  choose (op.testBit 0) (cell a b false false) |||
  choose (op.testBit 1) (cell a b false true) |||
  choose (op.testBit 2) (cell a b true false) |||
  choose (op.testBit 3) (cell a b true true)

theorem cellBit (a b r : Nat) (x y : Bool) :
    (cell a b x y).testBit r =
      (widthMask.testBit r && (a.testBit r == x) && (b.testBit r == y)) := by
  cases h : widthMask.testBit r <;> cases ha : a.testBit r <;>
    cases hb : b.testBit r <;> cases x <;> cases y <;>
    simp [cell, Nat.testBit_and, Nat.testBit_xor, h, ha, hb]

theorem chooseBit (f : Bool) (w r : Nat) :
    (choose f w).testBit r = (f && w.testBit r) := by
  cases f <;> simp [choose]

theorem gateBit (a b op r : Nat) :
    (gate a b op).testBit r =
      (widthMask.testBit r &&
        op.testBit ((if a.testBit r then 2 else 0) + (if b.testBit r then 1 else 0))) := by
  cases h : widthMask.testBit r <;> cases ha : a.testBit r <;>
    cases hb : b.testBit r <;>
    simp [gate, cellBit, chooseBit, Nat.testBit_or, h, ha, hb]

theorem gateCell (a b op : Nat) (x y : Bool) :
    gate a b op &&& cell a b x y =
      choose (op.testBit ((if x then 2 else 0) + (if y then 1 else 0))) (cell a b x y) := by
  apply Nat.eq_of_testBit_eq
  intro r
  cases h : widthMask.testBit r <;> cases ha : a.testBit r <;>
    cases hb : b.testBit r <;> cases x <;> cases y <;>
    simp [Nat.testBit_and, cellBit, chooseBit, gateBit, h, ha, hb]

def mixed (target fiber : Nat) : Bool :=
  let used := target &&& fiber
  (used != 0) && (used != fiber)

def blocks (target a b : Nat) : Bool :=
  mixed target (cell a b false false) || mixed target (cell a b false true) ||
  mixed target (cell a b true false) || mixed target (cell a b true true)

theorem gateNotMixed (a b op : Nat) (x y : Bool) :
    mixed (gate a b op) (cell a b x y) = false := by
  unfold mixed
  rw [gateCell]
  cases op.testBit ((if x then 2 else 0) + (if y then 1 else 0)) <;> simp [choose]

theorem blockedGate (target a b op : Nat) (obstruction : blocks target a b = true) :
    gate a b op ≠ target := by
  intro same
  subst target
  simp [blocks, gateNotMixed] at obstruction

theorem memJoin {a : Nat} {xs ys : List Nat} (h : a ∈ xs ++ ys) : a ∈ xs ∨ a ∈ ys := by
  induction xs with
  | nil => exact Or.inr h
  | cons x xs ih =>
    simp only [List.cons_append, List.mem_cons] at h ⊢
    exact h.elim (fun eq => Or.inl (Or.inl eq))
      (fun rest => (ih rest).elim (fun left => Or.inl (Or.inr left)) Or.inr)

theorem memLeft {a : Nat} {xs ys : List Nat} (h : a ∈ xs) : a ∈ xs ++ ys := by
  induction xs with
  | nil => cases h
  | cons x xs ih =>
    simp only [List.cons_append, List.mem_cons] at h ⊢
    exact h.elim Or.inl (fun rest => Or.inr (ih rest))

theorem memRight {a : Nat} (xs : List Nat) {ys : List Nat} (h : a ∈ ys) : a ∈ xs ++ ys := by
  induction xs with
  | nil => exact h
  | cons x xs ih => exact List.mem_cons.mpr (Or.inr ih)

def bindValues (xs : List Nat) (values : Nat → List Nat) : List Nat :=
  xs.foldr (fun x rest => values x ++ rest) []

theorem memBindValues {a x : Nat} {xs : List Nat} {values : Nat → List Nat}
    (hx : x ∈ xs) (ha : a ∈ values x) : a ∈ bindValues xs values := by
  induction xs with
  | nil => cases hx
  | cons y ys ih =>
    change a ∈ values y ++ bindValues ys values
    rcases List.mem_cons.mp hx with same | rest
    · subst y
      exact memLeft ha
    · exact memRight (values y) (ih rest)

def rawValues (wires : List Nat) : List Nat :=
  bindValues wires fun a => bindValues wires fun b => operations.map (gate a b)

def addUnique (seen : List Nat) (value : Nat) : List Nat :=
  if seen.any (fun prior => prior == value) then seen else value :: seen

def distinct (xs : List Nat) : List Nat := xs.foldl addUnique []

theorem memberAdded {a v : Nat} {known : List Nat} (h : a = v ∨ a ∈ known) :
    a ∈ addUnique known v := by
  unfold addUnique
  split
  · rename_i old
    obtain ⟨prior, present, same⟩ := List.any_eq_true.mp old
    have valuePresent : v ∈ known := (beq_iff_eq _ _).mp same ▸ present
    exact h.elim (fun eq => eq ▸ valuePresent) id
  · exact List.mem_cons.mpr h

theorem foldCovers {a : Nat} (xs seen : List Nat) (h : a ∈ seen ∨ a ∈ xs) :
    a ∈ xs.foldl addUnique seen := by
  induction xs generalizing seen with
  | nil =>
    exact h.elim id (fun empty => False.elim (List.not_mem_nil a empty))
  | cons x xs ih =>
    apply ih
    rcases h with known | newMember
    · exact Or.inl (memberAdded (Or.inr known))
    · rcases List.mem_cons.mp newMember with same | rest
      · exact Or.inl (memberAdded (Or.inl same))
      · exact Or.inr rest

def values (wires : List Nat) : List Nat := distinct (rawValues wires)

theorem gateInValues {a b op : Nat} {wires : List Nat}
    (ha : a ∈ wires) (hb : b ∈ wires) (hop : op ∈ operations) :
    gate a b op ∈ values wires :=
  foldCovers _ [] (Or.inr (memBindValues ha (memBindValues hb
    (List.mem_map.mpr ⟨op, hop, rfl⟩))))

def prior (first : Nat) : List Nat := base ++ [first]

def beforeLast (target first : Nat) : Bool :=
  (prior first).all (fun a => (a != target) && (prior first).all (blocks target a))

def withSecond (target first second : Nat) : Bool :=
  (second != target) && ((prior first ++ [second]).all
    (fun v => blocks target second v && blocks target v second))

def checkFirst (target first : Nat) : Bool :=
  beforeLast target first && (values (prior first)).all (withSecond target first)

def excludes (target : Nat) : Bool := (values base).all (checkFirst target)

-- The first two gates can use any earlier wire. The output can be a free wire,
-- either of the first two outputs, or the result of the third gate.
def HasCircuit (target : Nat) : Prop :=
  ∃ a ∈ base, ∃ b ∈ base, ∃ p ∈ operations,
  ∃ c ∈ prior (gate a b p), ∃ d ∈ prior (gate a b p), ∃ q ∈ operations,
  let first := gate a b p
  let second := gate c d q
  let wires := prior first ++ [second]
  target ∈ wires ∨
    ∃ left ∈ wires, ∃ right ∈ wires, ∃ op ∈ operations, gate left right op = target

theorem absentEarlier (target first v : Nat) (checked : beforeLast target first = true)
    (member : v ∈ prior first) : v ≠ target :=
  fun equal => by
    have h := (Bool.and_eq_true _ _).mp (List.all_eq_true.mp checked v member)
    simp [equal] at h

theorem rejectState (target first second : Nat) (earlier : beforeLast target first = true)
    (later : withSecond target first second = true) :
    target ∉ prior first ++ [second] ∧
    ∀ left ∈ prior first ++ [second], ∀ right ∈ prior first ++ [second],
      ∀ op : Nat, gate left right op ≠ target := by
  have late := (Bool.and_eq_true _ _).mp later
  have newPairs := List.all_eq_true.mp late.2
  constructor
  · intro found
    rcases memJoin found with old | newMember
    · exact absentEarlier target first target earlier old rfl
    · have eq : target = second := (List.mem_cons.mp newMember).resolve_right (List.not_mem_nil _)
      simp [eq] at late
  · intro left hl right hr op
    apply blockedGate
    rcases memJoin hl with oldLeft | newLeft
    · rcases memJoin hr with oldRight | newRight
      · exact List.all_eq_true.mp ((Bool.and_eq_true _ _).mp
          (List.all_eq_true.mp earlier left oldLeft)).2 right oldRight
      · have eq : right = second := (List.mem_cons.mp newRight).resolve_right (List.not_mem_nil _)
        rw [eq]
        exact ((Bool.and_eq_true _ _).mp (newPairs left hl)).2
    · have eq : left = second := (List.mem_cons.mp newLeft).resolve_right (List.not_mem_nil _)
      rw [eq]
      exact ((Bool.and_eq_true _ _).mp (newPairs right hr)).1

theorem checkSound (target : Nat) (checked : excludes target = true) :
    ¬ HasCircuit target := by
  rintro ⟨a, ha, b, hb, p, hp, c, hc, d, hd, q, hq, output⟩
  let first := gate a b p
  let second := gate c d q
  have step := (Bool.and_eq_true _ _).mp
    (List.all_eq_true.mp checked first (gateInValues ha hb hp))
  have last := List.all_eq_true.mp step.2 second (gateInValues hc hd hq)
  have denied := rejectState target first second step.1 last
  rcases output with earlier | ⟨left, hl, right, hr, op, _, same⟩
  · exact denied.1 earlier
  · exact denied.2 left hl right hr op same

end ThreeGateExclusion
