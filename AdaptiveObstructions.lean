import Lean

/-!
# Adaptive lower bounds from small sets of labelled partial tables

An example is a packed truth table paired with the mask of its safe fills.
Only the listed row probes may be used. Labels and their occurrence in the
circuit census are checked by the accompanying Python computation.
-/

namespace AdaptiveObstructions

abbrev Example := Nat × Nat
abbrev Row := Fin 16
abbrev Fill := Fin 8

def safe (entry : Example) (fill : Fill) : Bool :=
  entry.2.testBit fill.val

inductive Decision where
  | fill : Fill → Decision
  | probe : Row → Decision → Decision → Decision

def Decision.depth : Decision → Nat
  | .fill _ => 0
  | .probe _ left right => (max left.depth right.depth).succ

def Decision.eval : Decision → Nat → Fill
  | .fill f, _ => f
  | .probe row left right, word =>
    if word.testBit row.val then right.eval word else left.eval word

def Decision.uses (rows : List Row) : Decision → Bool
  | .fill _ => true
  | .probe row left right => decide (row ∈ rows) && (left.uses rows && right.uses rows)

def Works (tree : Decision) (examples : List Example) : Prop :=
  ∀ e ∈ examples, safe e (tree.eval e.1) = true

def restrict (examples : List Example) (row : Row) (bit : Bool) : List Example :=
  examples.filter (fun e => decide (e.1.testBit row.val = bit))

def fills : List Fill := [0, 1, 2, 3, 4, 5, 6, 7]

private theorem everyFill : ∀ f : Fill, f ∈ fills := by decide

def hasCommon (examples : List Example) : Bool :=
  fills.any (fun f => examples.all (fun e => safe e f))

private theorem cannotFill (examples : List Example) (blocked : (!hasCommon examples) = true)
    (f : Fill) : ¬ Works (.fill f) examples := by
  intro correct
  have allSafe : examples.all (fun e => safe e f) = true :=
    List.all_eq_true.mpr correct
  have common : hasCommon examples = true :=
    List.any_eq_true.mpr ⟨f, everyFill f, allSafe⟩
  rw [common] at blocked
  cases blocked

def probeCheck (child : List Example → Bool) (examples : List Example) (row : Row) : Bool :=
  let zero := restrict examples row false
  let one := restrict examples row true
  zero.isEmpty || (one.isEmpty || (child one || child zero))

/-- A constant row supplies no information, so it does not need a recursive
check. Otherwise the adversary must have a blocking answer for every row. -/
def blocks (rows : List Row) : Nat → List Example → Bool
  | 0, examples => !hasCommon examples
  | n + 1, examples =>
    !hasCommon examples && rows.all (probeCheck (blocks rows n) examples)

private theorem both (a b : Bool) (h : (a && b) = true) : a = true ∧ b = true := by
  cases a <;> cases b <;> cases h <;> exact ⟨rfl, rfl⟩

private theorem either (a b : Bool) (h : (a || b) = true) : a = true ∨ b = true := by
  cases a <;> cases b <;> cases h <;> simp

private theorem noCommonOfBlocks (rows : List Row) (n : Nat) (examples : List Example)
    (h : blocks rows n examples = true) : (!hasCommon examples) = true := by
  cases n with
  | zero => exact h
  | succ _ => exact (both _ _ h).1

private theorem worksAfterProbe (examples : List Example) (row : Row) (bit : Bool)
    (left right : Decision) (correct : Works (.probe row left right) examples) :
    Works (if bit then right else left) (restrict examples row bit) := by
  intro e member
  have filtered : e ∈ examples.filter (fun (entry : Example) =>
      decide (entry.1.testBit row.val = bit)) := member
  obtain ⟨original, value⟩ := List.mem_filter.mp filtered
  have accepted := correct e original
  cases bit <;> simpa [Decision.eval, of_decide_eq_true value] using accepted

private theorem staysOnOtherSide (examples : List Example) (row : Row) (bit : Bool)
    (empty : (restrict examples row bit).isEmpty = true) :
    ∀ e ∈ examples, e ∈ restrict examples row (!bit) := by
  intro e member
  have impossible : e.1.testBit row.val ≠ bit := by
    intro value
    have belongs : e ∈ restrict examples row bit :=
      List.mem_filter.mpr ⟨member, decide_eq_true value⟩
    generalize equation : restrict examples row bit = side at empty belongs
    cases side with
    | nil => cases belongs
    | cons _ _ => cases empty
  have opposite : e.1.testBit row.val = !bit := by
    cases bit <;> cases observed : e.1.testBit row.val <;> simp_all
  exact List.mem_filter.mpr ⟨member, decide_eq_true opposite⟩

/-- If the Boolean checker accepts, no tree of the given depth works on
every example. Induction on the tree also covers repeated and constant probes. -/
theorem rejectsWithinBudget (rows : List Row) (tree : Decision) :
    ∀ n examples, tree.depth ≤ n → tree.uses rows = true →
      blocks rows n examples = true → ¬ Works tree examples := by
  induction tree with
  | fill f =>
    intro n examples _ _ blocked
    exact cannotFill examples (noCommonOfBlocks rows n examples blocked) f
  | probe row left right leftIH rightIH =>
    intro n examples bound permitted blocked correct
    cases n with
    | zero => exact False.elim (Nat.not_succ_le_zero _ bound)
    | succ n =>
      have children : max left.depth right.depth ≤ n := Nat.le_of_succ_le_succ bound
      have leftBound := Nat.le_trans (Nat.le_max_left _ _) children
      have rightBound := Nat.le_trans (Nat.le_max_right _ _) children
      have allUsed := both _ _ permitted
      have rowMem : row ∈ rows := of_decide_eq_true allUsed.1
      have uses := both _ _ allUsed.2
      have validRows := (both _ _ blocked).2
      have valid := List.all_eq_true.mp validRows row rowMem
      have leftWorks := worksAfterProbe examples row false left right correct
      have rightWorks := worksAfterProbe examples row true left right correct
      rcases either _ _ valid with noZero | rest
      · exact rightIH (n + 1) examples (Nat.le_trans rightBound (Nat.le_succ n))
          uses.2 blocked (fun e mem => rightWorks e (staysOnOtherSide examples row false noZero e mem))
      rcases either _ _ rest with noOne | genuine
      · exact leftIH (n + 1) examples (Nat.le_trans leftBound (Nat.le_succ n))
          uses.1 blocked (fun e mem => leftWorks e (staysOnOtherSide examples row true noOne e mem))
      rcases either _ _ genuine with oneLoses | zeroLoses
      · exact rightIH n _ rightBound uses.2 oneLoses rightWorks
      · exact leftIH n _ leftBound uses.1 zeroLoses leftWorks

/-- The obstruction also defeats a policy for any family containing the
displayed labelled examples. -/
theorem rulesOutSupersets (rows : List Row) (n : Nat) (core family : List Example)
    (accepts : blocks rows n core = true) (included : ∀ e ∈ core, e ∈ family)
    (tree : Decision) (bound : tree.depth ≤ n) (permitted : tree.uses rows = true) :
    ¬ Works tree family := by
  intro correct
  exact rejectsWithinBudget rows tree n core bound permitted accepts
    (fun e mem => correct e (included e mem))

abbrev Key := Nat × List Example

abbrev Checked (rows : List Row) (n : Nat) (examples : List Example) :=
  {value : Bool // blocks rows n examples = value}

structure Saved (rows : List Row) where
  key : Key
  value : Bool
  certifies : blocks rows key.1 key.2 = value

abbrev Memo (rows : List Row) := Lean.HashMap Key (Saved rows)

private def remembered (rows : List Row) (n : Nat) (examples : List Example) :
    StateM (Memo rows) (Option (Checked rows n examples)) := do
  let cache ← get
  match cache.find? (n, examples) with
  | none => return none
  | some saved =>
    if atKey : saved.key = (n, examples) then
      return some ⟨saved.value, by simpa only [atKey] using saved.certifies⟩
    else
      return none

private def checkedAll {α : Type} {Cache : Type} (p : α → Bool)
    (check : (x : α) → StateM Cache {b : Bool // p x = b}) :
    (xs : List α) → StateM Cache {b : Bool // xs.all p = b}
  | [] => pure ⟨true, rfl⟩
  | x :: xs => do
    let current ← check x
    match current with
    | ⟨false, thisFalse⟩ => return ⟨false, by simp [List.all, thisFalse]⟩
    | ⟨true, thisTrue⟩ =>
      let tail ← checkedAll p check xs
      return ⟨tail.val, by simp [List.all, thisTrue, tail.property]⟩

private def checkRow {Cache : Type} (child : List Example → Bool)
    (recur : (xs : List Example) → StateM Cache {b : Bool // child xs = b})
    (examples : List Example) (row : Row) :
    StateM Cache {b : Bool // probeCheck child examples row = b} := do
  let zero := restrict examples row false
  let one := restrict examples row true
  match z : zero.isEmpty with
  | true => return ⟨true, by simp [probeCheck, zero, z]⟩
  | false =>
    match o : one.isEmpty with
    | true => return ⟨true, by simp [probeCheck, zero, one, z, o]⟩
    | false =>
      let right ← recur one
      match right with
      | ⟨true, r⟩ => return ⟨true, by simp [probeCheck, zero, one, z, o, r]⟩
      | ⟨false, r⟩ =>
        let left ← recur zero
        return ⟨left.val, by simp [probeCheck, zero, one, z, o, r, left.property]⟩

/-- Cache entries carry a proof of their Boolean value and are reused only
after verifying their depth and labelled examples match the requested key. -/
private def calculate (rows : List Row) : (n : Nat) → (examples : List Example) →
    StateM (Memo rows) (Checked rows n examples)
  | 0, examples => pure ⟨!hasCommon examples, rfl⟩
  | n + 1, examples => do
    if let some old ← remembered rows (n + 1) examples then
      return old
    let result : Checked rows (n + 1) examples ←
      match common : hasCommon examples with
      | true => pure ⟨false, by simp [blocks, common]⟩
      | false => do
        let checks ← checkedAll (probeCheck (blocks rows n) examples)
          (checkRow (blocks rows n) (calculate rows n) examples) rows
        return ⟨checks.val, by simp [blocks, common, checks.property]⟩
    modify fun cache => cache.insert (n + 1, examples)
      ⟨(n + 1, examples), result.val, result.property⟩
    return result

def cachedBlocks (rows : List Row) (n : Nat) (examples : List Example) : Bool :=
  ((calculate rows n examples).run Lean.HashMap.empty).1.val

theorem cachedBlocksCorrect (rows : List Row) (n : Nat) (examples : List Example) :
    blocks rows n examples = cachedBlocks rows n examples :=
  ((calculate rows n examples).run Lean.HashMap.empty).1.property

def d123Rows : List Row := [2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15]

def d123Core : List Example := [
  (40988, 128), (43540, 96), (43944, 12), (44972, 140), (44984, 64), (44988, 140), (45232, 17), (46260, 1),
  (47028, 8), (47924, 128), (48044, 64), (48056, 140), (48060, 140), (48828, 132), (49212, 8), (49340, 128),
  (49932, 8), (49968, 8), (49980, 1), (50060, 144), (51336, 17), (51592, 32), (52260, 64), (52376, 2),
  (53040, 9), (53052, 8), (54676, 32), (55188, 128), (56596, 32), (56628, 128), (56716, 48), (56748, 96),
  (57244, 160), (57760, 32), (60328, 132), (60844, 96), (60944, 2), (61068, 80), (61096, 196), (61112, 8),
  (61116, 196), (61356, 200), (61456, 17), (61464, 64), (61500, 9), (62268, 8), (62396, 144), (62644, 48),
  (62740, 32), (62748, 128), (62896, 48), (62904, 96), (63156, 96), (63412, 160), (63672, 80), (63928, 96),
  (64004, 2), (64168, 196), (64172, 8), (64176, 80), (64188, 196), (64440, 200), (64512, 9), (64652, 144),
  (64688, 144), (65284, 63), (65304, 96), (65312, 159), (65316, 96), (65416, 53), (65432, 6), (65444, 6),
  (65460, 249)
]

theorem d123Accepted : blocks d123Rows 6 d123Core = true :=
  (cachedBlocksCorrect d123Rows 6 d123Core).trans (by native_decide)

theorem d123LowerBound (family : List Example)
    (included : ∀ e ∈ d123Core, e ∈ family) (tree : Decision)
    (depth : tree.depth ≤ 6) (known : tree.uses d123Rows = true) :
    ¬ Works tree family :=
  rulesOutSupersets d123Rows 6 d123Core family d123Accepted included tree depth known

#print axioms d123LowerBound

def d224Rows : List Row := [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15]

def d224Core : List Example := [
  (33682, 32), (34196, 32), (35122, 32), (35156, 32), (41046, 8), (42246, 8), (42480, 1), (42486, 8),
  (42662, 1), (42934, 32), (43622, 1), (43766, 140), (43894, 32), (44006, 64), (44022, 140), (44726, 64),
  (44880, 1), (44886, 8), (44966, 140), (44982, 140), (45042, 132), (49206, 8), (49926, 8), (50160, 1),
  (50166, 8), (50886, 1), (51158, 32), (52326, 1), (52470, 140), (52598, 32), (52710, 64), (52726, 140),
  (52950, 64), (53040, 1), (53046, 8), (53190, 140), (53206, 140), (53236, 132), (58162, 32), (58166, 128),
  (58352, 176), (58354, 176), (58356, 64), (58358, 176), (58708, 32), (58710, 128), (58864, 176), (58866, 64),
  (58868, 176), (58870, 176), (59126, 144), (60070, 132), (60130, 196), (60146, 212), (60148, 32), (60386, 8),
  (60402, 228), (60614, 132), (60644, 196), (60658, 32), (60660, 212), (60900, 8), (60916, 228), (61090, 196),
  (61106, 8), (61124, 196), (61140, 8), (61232, 176), (61234, 176), (61236, 64), (61238, 176), (61264, 176),
  (61266, 64), (61268, 176), (61270, 176), (61286, 144), (61346, 212), (61348, 32), (61362, 228), (61378, 32),
  (61380, 212), (61396, 228)
]

theorem d224Accepted : blocks d224Rows 7 d224Core = true :=
  (cachedBlocksCorrect d224Rows 7 d224Core).trans (by native_decide)

theorem d224LowerBound (family : List Example)
    (included : ∀ e ∈ d224Core, e ∈ family) (tree : Decision)
    (depth : tree.depth ≤ 7) (known : tree.uses d224Rows = true) :
    ¬ Works tree family :=
  rulesOutSupersets d224Rows 7 d224Core family d224Accepted included tree depth known

#print axioms d224LowerBound

def d233Rows : List Row := [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15]

def d233Core : List Example := [
  (24486, 8), (36850, 64), (38838, 32), (39414, 8), (39798, 32), (39926, 128), (40630, 64), (40854, 8),
  (40886, 128), (49206, 8), (49926, 8), (50166, 8), (50886, 1), (51938, 64), (52194, 128), (52326, 1),
  (52898, 64), (52914, 128), (52966, 196), (53046, 8), (53236, 4), (53238, 200), (54002, 112), (54066, 32),
  (54256, 176), (54258, 176), (54260, 64), (54516, 112), (54770, 64), (54774, 184), (55030, 144), (55254, 2),
  (55286, 168), (55792, 144), (55974, 128), (56048, 208), (56050, 208), (56052, 32), (56054, 208), (56306, 224),
  (56562, 32), (56566, 216), (56694, 2), (56806, 4), (56822, 232), (57046, 4), (57078, 200), (57122, 112),
  (57138, 176), (57140, 64), (57156, 112), (57170, 64), (57174, 184), (57190, 144), (57206, 168), (57232, 144),
  (57250, 208), (57252, 32), (57254, 208), (57282, 32), (57286, 216), (57302, 232), (57318, 200), (57332, 248)
]

theorem firstDeletionRejected : blocks d233Rows 7 (d233Core.drop 1) = false :=
  (cachedBlocksCorrect d233Rows 7 (d233Core.drop 1)).trans (by native_decide)

#print axioms firstDeletionRejected
#print axioms cachedBlocksCorrect
#print axioms rejectsWithinBudget
#print axioms rulesOutSupersets

end AdaptiveObstructions
