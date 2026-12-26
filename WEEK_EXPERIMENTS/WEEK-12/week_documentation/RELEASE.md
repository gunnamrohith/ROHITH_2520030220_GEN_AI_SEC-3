# DSA tutor v0.2

24 December 2026 · Experiment 12

The command-line demo now reads the selected generation setting from
defaults.json. Greedy decoding passed 7 of 10 questions in the Week 11
evaluation. See [ADR-001](ADR-001.md) for alternatives and limitations.

- Run `python3 experiment12.py` to check the 90 saved answers offline.
- Add `--demo` in a Python environment with torch and transformers to
  generate one live answer using the selected default.
- The evidence folder preserves the Week 11 evaluation inputs and results.
  The original Week 11 application is unchanged.

This is a local source release. The ZIP contains no model weights.
