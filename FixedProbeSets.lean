import Lean

/-!
# Minimum fixed probes for two labelled finite classes

The input data are the two opposite-fill classes enumerated in Cycle 14.
The Lean statements concern these exact lists. They do not assume or
machine-check a complete census of small circuits.
-/

namespace FixedProbeSets

-- A table is a four-input mask with row zero in the low bit. The two
-- classes below are partial masks with the low bit cleared.

def onlyZero : List Nat := [
  60, 90, 102, 136, 160, 192, 780, 816, 1020, 1290, 1360, 1530,
  1542, 2056, 2560, 2720, 2730, 3072, 3264, 3276, 3900, 3930, 4080, 4386,
  4420, 4590, 4626, 5140, 7710, 8224, 8704, 8840, 8874, 10280, 10794, 12288,
  12480, 12528, 13116, 13158, 13260, 13878, 15360, 15420, 15564, 15600, 16128, 16320,
  16448, 17408, 17544, 17612, 18504, 19532, 20480, 20640, 20720, 21850, 21862, 21930,
  22102, 23040, 23130, 23210, 23280, 24320, 24480, 24672, 26112, 26214, 26282, 26316,
  27242, 27756, 28784, 30464, 30600, 30840, 32896, 33410, 33924, 34816, 34850, 34884,
  34952, 34986, 35020, 35466, 35980, 37008, 38550, 39168, 39270, 39338, 39372, 39578,
  40092, 40960, 40970, 41040, 41120, 41130, 41200, 41634, 42240, 42330, 42410, 42480,
  42662, 43176, 43520, 43530, 43554, 43610, 43622, 43656, 43680, 44800, 44880, 45050,
  45232, 46260, 47872, 47940, 48110, 48830, 49152, 49164, 49200, 49344, 49356, 49392,
  49920, 49980, 50124, 50160, 50372, 50886, 51400, 52224, 52236, 52284, 52292, 52326,
  52360, 52416, 52992, 53040, 53244, 53456, 53970, 56576, 56610, 56814, 57054, 57568,
  60138, 60652, 60928, 61098, 61132, 61440, 61488, 61500, 61520, 61530, 61600, 61632,
  62208, 62220, 62460, 62720, 62730, 62970, 63222, 63736, 64000, 64170, 64240, 64512,
  64716, 64752, 65340, 65370, 65382, 65416, 65440, 65472
]

def onlyOne : List Nat := [
  62, 94, 118, 152, 164, 194, 782, 818, 1022, 1294, 1364, 1534,
  1798, 2312, 2564, 2804, 2814, 3074, 3314, 3326, 3902, 3934, 4004, 4014,
  4034, 4046, 4094, 4402, 4436, 4606, 4882, 5396, 7966, 8480, 8720, 8924,
  8958, 11564, 12078, 12290, 12494, 12542, 13118, 13174, 13208, 13242, 13250, 13298,
  13310, 14134, 14648, 15162, 15374, 15410, 15554, 15614, 16142, 16178, 16190, 16334,
  16370, 16382, 16704, 17424, 17594, 17662, 19274, 20302, 20484, 20654, 20734, 21854,
  21878, 21912, 21924, 21980, 22004, 22014, 22358, 22872, 23054, 23124, 23204, 23294,
  23900, 24334, 24404, 24414, 24494, 24564, 24574, 25442, 25956, 26162, 26196, 26264,
  26366, 26984, 28526, 29554, 30068, 30514, 30548, 30582, 30650, 30684, 30718, 31610,
  32124, 32638, 34694, 34934, 35070, 36750, 37778, 38292, 39218, 39252, 39320, 39422,
  40862, 41054, 41214, 42254, 42324, 42404, 42494, 43432, 43604, 43672, 43684, 44814,
  44894, 45054, 46002, 47030, 47922, 47990, 48126, 49086, 49214, 49406, 49934, 49970,
  50114, 50174, 51656, 52274, 52376, 52418, 53006, 53054, 53246, 54740, 55254, 56660,
  56694, 56830, 57310, 57824, 60394, 60908, 60944, 61114, 61148, 61454, 61604, 61634,
  62258, 62270, 62462, 62804, 62814, 62974, 63478, 63992, 64004, 64174, 64244, 64514,
  64718, 64754, 65342, 65374, 65398, 65432, 65444, 65474
]

def obstructionPairs : List (Nat × Nat) := [
  (60, 62), (90, 94), (102, 118), (1542, 1798),
  (33410, 194), (33924, 164), (37008, 152), (1020, 1364),
  (1530, 30650), (3930, 4882), (780, 11564), (102, 12494),
  (60, 2804), (90, 17594), (1020, 32124), (34850, 194),
  (40970, 3074), (49200, 8720), (45050, 15162)
]

def oneCodes : List Nat := [
  1, 2, 4, 11, 13, 14, 19, 24, 27, 31, 37, 40, 45, 47, 55, 58,
  59, 60, 61, 63, 70, 72, 78, 79, 87, 89, 91, 92, 94, 95, 103, 105,
  106, 109, 110, 111, 120, 123, 125, 126, 127, 139, 141, 142, 148, 155, 156, 159,
  162, 170, 173, 175, 179, 181, 184, 187, 189, 191, 193, 201, 206, 207, 211, 214,
  216, 219, 222, 223, 229, 230, 232, 237, 238, 239, 247, 249, 250, 252, 255
]

/-- Rows 1, 2, 4 and 8 get independent flags. The other eleven rows
are represented by the eleven bits of extra, in extraRows order. -/
structure Probes where
  row1 : Bool
  row2 : Bool
  row4 : Bool
  row8 : Bool
  extra : Fin 2048

def extraRows : List (Nat × Nat) :=
  [(0, 3), (1, 5), (2, 6), (3, 7), (4, 9), (5, 10),
    (6, 11), (7, 12), (8, 13), (9, 14), (10, 15)]

def extraCount (extra : Fin 2048) : Nat :=
  (extraRows.filter fun entry => extra.val.testBit entry.1).length

def probeCount (p : Probes) : Nat :=
  extraCount p.extra + (if p.row1 then 1 else 0) +
    (if p.row2 then 1 else 0) + (if p.row4 then 1 else 0) + (if p.row8 then 1 else 0)

def observe (p : Probes) (table : Nat) : Nat :=
  let rest := extraRows.foldl
    (fun bits (i, row) => if p.extra.val.testBit i && table.testBit row
      then bits ||| (1 <<< (i + 4)) else bits) 0
  (if p.row1 && table.testBit 1 then 1 else 0) |||
    (if p.row2 && table.testBit 2 then 2 else 0) |||
    (if p.row4 && table.testBit 4 then 4 else 0) |||
    (if p.row8 && table.testBit 8 then 8 else 0) ||| rest

/-- The rule may do anything on observations unconstrained by either list. -/
def Resolves (p : Probes) : Prop :=
  ∃ rule : Nat → Bool,
    (∀ table ∈ onlyZero, rule (observe p table) = false) ∧
    (∀ table ∈ onlyOne, rule (observe p table) = true)

theorem collisionRulesOut (p : Probes) {zero one : Nat}
    (hz : zero ∈ onlyZero) (ho : one ∈ onlyOne)
    (hsame : observe p zero = observe p one) : ¬ Resolves p := by
  rintro ⟨rule, zeroCorrect, oneCorrect⟩
  have bad := zeroCorrect zero hz
  rw [hsame, oneCorrect one ho] at bad
  contradiction

def allFour (extra : Fin 2048) : Probes :=
  ⟨true, true, true, true, extra⟩

/-- Extra bits 0 through 3 select rows 3, 5, 6 and 7. -/
def firstEight : Probes :=
  allFour ⟨15, by decide⟩

theorem firstEightDistinguishesRowEightPair :
    observe firstEight 1542 ≠ observe firstEight 1798 := by decide

def eightRule (seen : Nat) : Bool :=
  oneCodes.contains seen

set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem rowsOneThroughEightResolve :
    probeCount firstEight = 8 ∧ Resolves firstEight := by
  refine ⟨by decide, eightRule, ?_, ?_⟩
  · have checked : onlyZero.all (fun table => decide (eightRule (observe firstEight table) = false)) = true := by
      decide
    intro table member
    exact of_decide_eq_true (List.all_eq_true.mp checked table member)
  · have checked : onlyOne.all (fun table => eightRule (observe firstEight table)) = true := by
      decide
    exact List.all_eq_true.mp checked

def validPair (pair : Nat × Nat) : Bool :=
  decide (pair.1 ∈ onlyZero) && decide (pair.2 ∈ onlyOne)

set_option maxHeartbeats 2000000 in
set_option maxRecDepth 4096 in
theorem everyObstructionHasTheListedLabels : obstructionPairs.all validPair = true := by
  decide

def isCollision (p : Probes) (pair : Nat × Nat) : Bool :=
  decide (observe p pair.1 = observe p pair.2)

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

set_option maxHeartbeats 12000000 in
set_option maxRecDepth 12000 in
theorem extraObstructionsChecked :
    allFin 2048 (fun extra =>
      if extraCount extra ≤ 3 then obstructionPairs.any (isCollision (allFour extra))
      else true) = true := by
  decide

theorem fourWithAtMostThreeExtraFail (extra : Fin 2048) (few : extraCount extra ≤ 3) :
    ¬ Resolves (allFour extra) := by
  have checked := allFin_sound 2048
    (fun e => if extraCount e ≤ 3 then obstructionPairs.any (isCollision (allFour e))
      else true) extraObstructionsChecked extra
  have somePair : obstructionPairs.any (isCollision (allFour extra)) = true := by
    simpa only [few, if_true] using checked
  obtain ⟨pair, member, collide⟩ := List.any_eq_true.mp somePair
  have valid := List.all_eq_true.mp everyObstructionHasTheListedLabels pair member
  change (decide (pair.1 ∈ onlyZero) && decide (pair.2 ∈ onlyOne)) = true at valid
  have labels := and_true_parts _ _ valid
  exact collisionRulesOut (allFour extra)
    (of_decide_eq_true labels.1) (of_decide_eq_true labels.2) (of_decide_eq_true collide)

set_option maxHeartbeats 2500000 in
set_option maxRecDepth 4096 in
theorem noAtMostSevenResolve (p : Probes) (small : probeCount p ≤ 7) :
    ¬ Resolves p := by
  rcases p with ⟨a, b, c, d, extra⟩
  cases a
  · exact collisionRulesOut _ (zero := 60) (one := 62) (by decide) (by decide) rfl
  · cases b
    · exact collisionRulesOut _ (zero := 90) (one := 94) (by decide) (by decide) rfl
    · cases c
      · exact collisionRulesOut _ (zero := 102) (one := 118) (by decide) (by decide) rfl
      · cases d
        · exact collisionRulesOut _ (zero := 1542) (one := 1798) (by decide) (by decide) rfl
        · apply fourWithAtMostThreeExtraFail
          change extraCount extra + 4 ≤ 3 + 4 at small
          exact Nat.le_of_add_le_add_right small

#print axioms rowsOneThroughEightResolve
#print axioms noAtMostSevenResolve
#print axioms firstEightDistinguishesRowEightPair

end FixedProbeSets
