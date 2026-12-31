# ATLAS ARC31 · One reminder, three possible histories

Cadence Continuity Inc. | 31 December 2026

This companion to the technical note reconstructs the finite census and rescores saved, synthetic answers. It uses Python 3.10 or later with the standard library. Extract the files together. In that directory, run one of the following commands.

    python verify.py

On Windows you can also use `py verify.py`. The check works offline, reads only the adjacent CSV, and never contacts a model or service.

## What is in the CSV

Each of the 336 rows contains two recorded answer sets, one for Gemma 4 31B and one for Qwen 2.5 Coder 14B. The order follows the scheduled inputs. No original responses, machine identifiers, service locations or private activity records are included. Use a text editor or the included Python reader to preserve the literal A, B and dash sequences.

- `case` indexes the 56 base examples from 0. `swap` is 1 for the variant with the two labels exchanged. Treat these as matched pairs.
- `sequence` records A, B and a dash for a skipped opportunity. `first` and `last` bound all permitted starts, numbered from 1, inclusive. `duration` counts consecutive opportunities excluded, including the starting visit.
- The three `view` values are stream (raw sequence plus the rule), clean (remaining visits for each start), and tallies (A and B counts per start).
- `reference`, `gemma` and `qwen` use A for an A win, B for a B win and T for a tie. AB allows either winner without a tie. ABT allows all three. MISSING and INVALID are misses. Each view is balanced by design across the seven possible nonempty sets.
- The models received different serving configurations. These saved labels support a scoring audit. They do not reproduce model inference or establish a model ranking.

## What the calculation checks

For each sequence, duration and permitted start interval, the exact method removes one whole interval per history. The shortcut instead lets visits that vary in eligibility count independently. The verifier regenerates the census of 498,702 cases and the separate duration check over 114,272 cases. Both count designed cases equally. Neither estimates real behavior.

To try another example, call `feasible("AAAABBB", 2, 1, 3)` or `loose("AAAABBB", 2, 1, 3)` from the verifier. The first yields B. The shortcut gives ABT.

