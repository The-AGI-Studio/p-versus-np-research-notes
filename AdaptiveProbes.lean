import Lean

/-!
# Seven adaptive probes for the supplied four-input classes

The two lists come from the numerical circuit inventories. This file
checks the explicit decision tree using those lists as its input.
-/

namespace AdaptiveProbes

abbrev KnownRow := Fin 15

/-- Indices 0 through 14 read truth-table rows 1 through 15. -/
def read (row : KnownRow) (table : Nat) : Bool :=
  table.testBit (row.val + 1)

inductive Decision where
  | fill : Bool → Decision
  | probe : KnownRow → Decision → Decision → Decision

def Decision.depth : Decision → Nat
  | .fill _ => 0
  | .probe _ left right => (max left.depth right.depth).succ

def Decision.eval : Decision → Nat → Bool
  | .fill answer, _ => answer
  | .probe row left right, table =>
    if read row table then right.eval table else left.eval table

def Decision.probesUsed : Decision → Nat → Nat
  | .fill _, _ => 0
  | .probe row left right, table =>
    (if read row table then right.probesUsed table else left.probesUsed table).succ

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

def zeroChild : Decision :=
  .probe 1
    (.probe 2
      (.probe 4
        (.probe 5
          (.probe 3
            (.fill false)
            (.probe 6
              (.fill true)
              (.fill false)))
          (.probe 7
            (.fill false)
            (.probe 9
              (.fill true)
              (.fill false))))
        (.probe 3
          (.probe 7
            (.fill false)
            (.probe 8
              (.fill true)
              (.fill false)))
          (.fill false)))
      (.probe 3
        (.probe 7
          (.fill false)
          (.probe 8
            (.fill true)
            (.fill false)))
        (.probe 4
          (.fill true)
          (.probe 7
            (.fill false)
            (.fill true)))))
    (.probe 2
      (.probe 3
        (.probe 9
          (.probe 5
            (.fill true)
            (.fill false))
          (.probe 4
            (.fill false)
            (.fill true)))
        (.probe 5
          (.probe 7
            (.fill false)
            (.fill true))
          (.fill true)))
      (.probe 3
        (.probe 4
          (.fill false)
          (.probe 7
            (.fill false)
            (.fill true)))
        (.probe 8
          (.probe 5
            (.fill false)
            (.fill true))
          (.probe 4
            (.fill true)
            (.fill false)))))

def oneChild : Decision :=
  .probe 1
    (.probe 2
      (.probe 3
        (.probe 8
          (.probe 4
            (.fill true)
            (.fill false))
          (.probe 5
            (.fill false)
            (.fill true)))
        (.probe 4
          (.probe 7
            (.fill false)
            (.fill true))
          (.fill true)))
      (.probe 3
        (.probe 5
          (.fill false)
          (.probe 7
            (.fill false)
            (.fill true)))
        (.probe 9
          (.probe 4
            (.fill false)
            (.fill true))
          (.probe 5
            (.fill true)
            (.fill false)))))
    (.probe 2
      (.probe 3
        (.probe 4
          (.probe 7
            (.fill false)
            (.fill true))
          (.fill false))
        (.probe 7
          (.probe 8
            (.fill true)
            (.fill false))
          (.fill true)))
      (.probe 4
        (.probe 3
          (.fill true)
          (.probe 7
            (.probe 8
              (.fill true)
              (.fill false))
            (.fill true)))
        (.probe 5
          (.probe 7
            (.probe 9
              (.fill true)
              (.fill false))
            (.fill true))
          (.probe 3
            (.probe 6
              (.fill true)
              (.fill false))
            (.fill true)))))

/-- The first probe has finite index 0, which reads truth-table row 1. -/
def sevenProbeTree : Decision := .probe 0 zeroChild oneChild


theorem firstLabelKeepsZero : sevenProbeTree.eval 60 = false := by decide

structure Classes where
  needZero : List Nat
  needOne : List Nat

def publishedClasses : Classes := ⟨onlyZero, onlyOne⟩

def Works (tree : Decision) (examples : Classes) : Prop :=
  (∀ table ∈ examples.needZero, tree.eval table = false) ∧
  (∀ table ∈ examples.needOne, tree.eval table = true)

set_option maxHeartbeats 3500000 in
set_option maxRecDepth 4096 in
theorem sevenProbeTreeWorks :
    sevenProbeTree.depth = 7 ∧ Works sevenProbeTree publishedClasses := by
  have zeroChecked :
      onlyZero.all (fun table => decide (sevenProbeTree.eval table = false)) = true := by
    decide
  have oneChecked :
      onlyOne.all (fun table => decide (sevenProbeTree.eval table = true)) = true := by
    decide
  refine ⟨by decide, ?_, ?_⟩
  · intro table member
    exact of_decide_eq_true (List.all_eq_true.mp zeroChecked table member)
  · intro table member
    exact of_decide_eq_true (List.all_eq_true.mp oneChecked table member)

theorem sevenProbesOccur :
    62 ∈ publishedClasses.needOne ∧ sevenProbeTree.probesUsed 62 = 7 :=
  ⟨by decide, by decide⟩

def restrict (examples : Classes) (row : KnownRow) (bit : Bool) : Classes :=
  let agrees := fun table => decide (read row table = bit)
  ⟨examples.needZero.filter agrees, examples.needOne.filter agrees⟩

def BothLabels (examples : Classes) : Prop :=
  (∃ table, table ∈ examples.needZero) ∧ (∃ table, table ∈ examples.needOne)

/-- An adversary can keep both labels possible, and can choose an
obstructed response to every offered probe while the budget is positive. -/
def Obstructed : Nat → Classes → Prop
  | 0, examples => BothLabels examples
  | n + 1, examples => BothLabels examples ∧
      ∀ row : KnownRow, ∃ bit : Bool, Obstructed n (restrict examples row bit)

theorem obstructionHasBoth (budget : Nat) (examples : Classes)
    (h : Obstructed budget examples) : BothLabels examples := by
  cases budget with
  | zero => exact h
  | succ _ => exact h.1

theorem worksAfterReading (examples : Classes) (row : KnownRow) (bit : Bool)
    (left right : Decision) (h : Works (.probe row left right) examples) :
    Works (if bit then right else left) (restrict examples row bit) := by
  constructor
  · intro table member
    have inFilter : table ∈ examples.needZero.filter (fun t => decide (read row t = bit)) := member
    obtain ⟨oldMember, observed⟩ := List.mem_filter.mp inFilter
    have actual := h.1 table oldMember
    cases bit <;> simpa [Decision.eval, of_decide_eq_true observed] using actual
  · intro table member
    have inFilter : table ∈ examples.needOne.filter (fun t => decide (read row t = bit)) := member
    obtain ⟨oldMember, observed⟩ := List.mem_filter.mp inFilter
    have actual := h.2 table oldMember
    cases bit <;> simpa [Decision.eval, of_decide_eq_true observed] using actual

/-- A finite obstruction rules out all adaptive decision trees in the
budget. The supplied data are checked for the upper bound separately. -/
theorem obstructionRulesOut (tree : Decision) :
    ∀ budget examples, tree.depth ≤ budget → Obstructed budget examples →
      ¬ Works tree examples := by
  induction tree with
  | fill answer =>
    intro budget examples _ obstruction correct
    obtain ⟨⟨zero, hz⟩, ⟨one, ho⟩⟩ := obstructionHasBoth budget examples obstruction
    cases answer
    · have impossible := correct.2 one ho
      cases impossible
    · have impossible := correct.1 zero hz
      cases impossible
  | probe row left right leftIH rightIH =>
    intro budget examples bound obstruction correct
    cases budget with
    | zero =>
      exact False.elim (Nat.not_succ_le_zero _ bound)
    | succ next =>
      have childrenDepth : max left.depth right.depth ≤ next :=
        Nat.le_of_succ_le_succ bound
      obtain ⟨bit, smaller⟩ := obstruction.2 row
      have branchCorrect := worksAfterReading examples row bit left right correct
      cases bit
      · exact leftIH next _ (Nat.le_trans (Nat.le_max_left _ _) childrenDepth)
          smaller branchCorrect
      · exact rightIH next _ (Nat.le_trans (Nat.le_max_right _ _) childrenDepth)
          smaller branchCorrect

#print axioms sevenProbeTreeWorks
#print axioms sevenProbesOccur
#print axioms firstLabelKeepsZero
#print axioms obstructionRulesOut

end AdaptiveProbes
