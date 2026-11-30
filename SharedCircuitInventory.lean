-- The replay script loads ThreeGateExclusion.lean before this file.
namespace SharedCircuitInventory

open ThreeGateExclusion

abbrev WirePair := Nat × Nat

inductive PairTree where
  | empty
  | leaf (pair : WirePair)
  | split (pivot : WirePair) (lower upper : PairTree)

def before (pair pivot : WirePair) : Bool :=
  pair.1 < pivot.1 || (pair.1 == pivot.1 && pair.2 < pivot.2)

def PairTree.has (tree : PairTree) (pair : WirePair) : Bool :=
  match tree with
  | .empty => false
  | .leaf entry => entry == pair
  | .split pivot lower upper =>
    if before pair pivot then lower.has pair else upper.has pair

def PairTree.all (tree : PairTree) (predicate : WirePair → Bool) : Bool :=
  match tree with
  | .empty => true
  | .leaf pair => predicate pair
  | .split _ lower upper => lower.all predicate && upper.all predicate

theorem PairTree.checked {tree : PairTree} {predicate : WirePair → Bool} {pair : WirePair}
    (allGood : tree.all predicate = true) (found : tree.has pair = true) :
    predicate pair = true := by
  induction tree with
  | empty => cases found
  | leaf entry =>
    have same : entry = pair := (beq_iff_eq _ _).mp found
    subst pair
    exact allGood
  | split pivot lower upper lowerIH upperIH =>
    have both := (Bool.and_eq_true _ _).mp allGood
    by_cases goesLeft : before pair pivot = true
    · exact lowerIH both.1 (by simpa [PairTree.has, goesLeft] using found)
    · exact upperIH both.2 (by simpa [PairTree.has, goesLeft] using found)

-- A page contains the bits for 256 consecutive truth-table words.
def marked (inventory : Array Nat) (word : Nat) : Bool :=
  match inventory[word / 256]? with
  | none => false
  | some page => page.testBit (word % 256)

def canonical (a b : Nat) : WirePair := if a ≤ b then (a, b) else (b, a)

def pairMarked (inventory : Array Nat) (pair : WirePair) : Bool :=
  operations.all (fun op =>
    marked inventory (gate pair.1 pair.2 op) && marked inventory (gate pair.2 pair.1 op))

theorem markedGate {inventory : Array Nat} {tree : PairTree} {a b op : Nat}
    (allMarked : tree.all (pairMarked inventory) = true)
    (hasPair : tree.has (canonical a b) = true) (hop : op ∈ operations) :
    marked inventory (gate a b op) = true := by
  have gateChecks := List.all_eq_true.mp (PairTree.checked allMarked hasPair) op hop
  by_cases ordered : a ≤ b
  · simp only [canonical, if_pos ordered] at gateChecks
    exact (Bool.and_eq_true _ _).mp gateChecks |>.1
  · simp only [canonical, if_neg ordered] at gateChecks
    exact (Bool.and_eq_true _ _).mp gateChecks |>.2

def stateWires (first second : Nat) : List Nat := prior first ++ [second]

def stateCovered (inventory : Array Nat) (tree : PairTree) (first second : Nat) : Bool :=
  let wires := stateWires first second
  wires.all (fun a => marked inventory a &&
    wires.all (fun b => tree.has (canonical a b)))

def statesCovered (inventory : Array Nat) (tree : PairTree) : Bool :=
  (values base).all (fun first =>
    (values (prior first)).all (stateCovered inventory tree first))

theorem circuitOutputMarked {inventory : Array Nat} {tree : PairTree}
    (reachableCovered : statesCovered inventory tree = true)
    (allMarked : tree.all (pairMarked inventory) = true)
    {target : Nat} (circuit : HasCircuit target) : marked inventory target = true := by
  rcases circuit with ⟨a, ha, b, hb, p, hp, c, hc, d, hd, q, hq, output⟩
  let first := gate a b p
  let second := gate c d q
  have firstCovered := List.all_eq_true.mp reachableCovered first (gateInValues ha hb hp)
  have secondCovered := List.all_eq_true.mp firstCovered second (gateInValues hc hd hq)
  have seen := List.all_eq_true.mp secondCovered
  rcases output with fromEarlierWire | ⟨left, hl, right, hr, op, hop, eq⟩
  · exact (Bool.and_eq_true _ _).mp (seen target fromEarlierWire) |>.1
  · rw [← eq]
    have coveredLeft := (Bool.and_eq_true _ _).mp (seen left hl)
    exact markedGate allMarked (List.all_eq_true.mp coveredLeft.2 right hr) hop

def fillCodes : List Nat := [0, 1, 2, 3, 4, 5, 6, 7]

def completion (entry fill : Nat) : Nat := entry ||| ((fill &&& 3) ||| ((fill &&& 4) <<< 4))

def negativeLabels (recorded : List (Nat × Nat)) : List (Nat × Nat) :=
  recorded.foldr (fun (word, mask) rest =>
    ((fillCodes.filter (fun fill => !mask.testBit fill)).map (fun fill => (word, fill))) ++ rest) []

def noTargetsMarked (inventory : Array Nat) (labels : List (Nat × Nat)) : Bool :=
  labels.all (fun (word, fill) => !marked inventory (completion word fill))

theorem excludeLabels {inventory : Array Nat} {tree : PairTree} {labels : List (Nat × Nat)}
    (reachableCovered : statesCovered inventory tree = true)
    (allMarked : tree.all (pairMarked inventory) = true)
    (maskChecks : noTargetsMarked inventory labels = true) :
    ∀ entry ∈ labels, ¬ HasCircuit (completion entry.1 entry.2) := by
  intro entry belongs circuit
  have flag := List.all_eq_true.mp maskChecks entry belongs
  rcases entry with ⟨word, fill⟩
  have hit := circuitOutputMarked reachableCovered allMarked circuit
  simp [hit] at flag

end SharedCircuitInventory
