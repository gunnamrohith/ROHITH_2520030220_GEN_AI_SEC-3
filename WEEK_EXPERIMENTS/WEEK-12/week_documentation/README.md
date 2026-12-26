# Experiment 12 — Select generation defaults from measured evidence

V Sameer Reddy · 2520030276 · Generative AI

## Aim

Compare the Week 11 results, choose the setting with the highest pass rate,
and record the reason in Architecture Decision Record 001 (ADR-001).

## Run on your Mac

1. Double-click the ZIP in Finder. Move the extracted 2520030276_WEEK12
   folder into Desktop → GENAI_EXPERIMENTS, beside 2520030276_WEEK11.
2. Open Terminal with Command + Space, type Terminal and press Return.
3. Run the following commands.

```bash
cd ~/Desktop/GENAI_EXPERIMENTS/2520030276_WEEK12
python3 experiment12.py
cat defaults.json
open -a TextEdit ADR-001.md
```

The offline check needs only Python 3. It checks the question IDs and seeds,
recounts the labels and compares the results with the saved summary.
If defaults.json is missing, it creates it. If an existing setting differs,
the check stops so you can inspect it. No model training is required.

## Optional live test on this Mac

From the same folder, use the existing course environment and cached model.

```bash
HF_HUB_OFFLINE=1 ../venv/bin/python experiment12.py --demo
```

The demo asks which structure follows LIFO order. Look for “stack” in the
answer and the automatic label “correct”. If you use another Mac without
that environment, create a new one and allow the first model download.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch transformers
python experiment12.py --demo
```

## Lab record

Use Shift + Command + 4 to capture the comparison and selected default
in Terminal, the decision in ADR-001.md, and the live answer if you ran it.
The original chart is available with `open evidence/pass_rate.png`.

**Result.** Greedy decoding passed 7 of 10 questions (70%). The next best
setting, temperature 0.3, passed 12 of 20 (60%). Greedy was selected for v0.2.

## Optional local Git tag

If your instructor asks for a version tag in the existing course repository,
run these from the Week 12 folder. Check the staged file list before committing.
If it contains unrelated changes or the tag already exists, stop and review.

```bash
git status --short
git tag --list v0.2
git add -- .
git diff --cached --name-only
```

After reviewing the list, run the following commands.

```bash
git commit -m "Experiment 12: select greedy decoding and record ADR-001"
git tag -a v0.2 -m "DSA tutor v0.2"
git show --no-patch v0.2
```

This creates a tag only on your Mac. No upload is required to run the experiment.
