# Cycle 26 · Checking the labels behind the six-probe bound

We checked which ways of filling three missing entries can be computed with at most three gates. Two calculations agreed on all 584 recorded labels in this four-input model, and both rejected the planted wrong label in the eight-label pilot. The result checks the inputs to an earlier finite lower bound, and the general P versus NP question remains open.

**Finite computation and failed control · 30 November 2026.**

## What was checked

[Cycle 25](cycle-25.md) checks a probe lower bound on 73 partial truth tables with missing rows 0, 1 and 6. Each table has $`2^3`$ possible fills. A fill is safe if the completed table is computed with at most three gates using any binary Boolean operation, free input and constant wires, and unrestricted fan-out. Each partial table in the experiment also needs some completion with at most two gates.

We first checked the eight labels for `??1110?000000101`. Only fill code 7, which puts a one in all three missing rows, was safe. Both enumerations rejected a changed label that called fill code 0 safe. The pilot took about 1.8 seconds including both circuit enumerations.

The full check rebuilt all 526 tables with at most two gates and all 3,000 with at most three gates by the packed-bit and scalar-row methods from [Cycle 10](cycle-10.md). The packed method compared each stored partial and fill mask directly. The scalar method grouped the completed strings by their known rows and compared the allowed fills. Both classified all 584 labels the same way as the stored data. Of these, 142 fills were safe and 442 were unsafe. The full run took about two seconds here and a repeat produced identical output.

## Reproduce

Run [the Python check](check_safe_fill_labels.py) from the repository root. The first command checks all labels. The second runs the first-table control and exits with a label mismatch.

~~~text
python -B check_safe_fill_labels.py
python -B check_safe_fill_labels.py --first --plant
~~~

The circuit census and all label counts in this cycle are computations. Cycle 25's Lean replay takes the labels as input.
