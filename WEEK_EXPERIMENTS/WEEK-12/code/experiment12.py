"""Experiment 12. Verify Week 11, choose a default and optionally try it live."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "evidence"
CONFIG = ROOT / "defaults.json"
SETTINGS = ["greedy", "T=0.3", "T=1.2", "T=1.2 + k=10", "T=1.2 + p=0.9"]


def read_csv(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def require(ok, message):
    if not ok:
        raise SystemExit("Check failed. " + message)


def evaluate():
    raw = read_csv("sweep_raw.csv")
    summary = read_csv("sweep_summary.csv")
    questions = json.loads((DATA / "golden.json").read_text(encoding="utf-8"))
    ids = {q["id"] for q in questions}
    require(len(ids) == len(questions) == 10, "Expected 10 distinct questions.")
    require([r["setting"] for r in summary] == SETTINGS, "Unexpected summary rows.")
    require(len(raw) == 90, "Expected the full 90-answer sweep.")
    require(not any(r["reviewed_label"].strip() for r in raw),
            "Manual reviews found. Reconcile them before using this ADR.")
    print("Experiment 12 | DSA tutor | v0.2")
    print(f"{'Setting':<20} {'Passed':>7} {'Rate':>7} {'Avg words':>11}")
    scores = {}
    for item in summary:
        name = item["setting"]
        group = [row for row in raw if row["setting"] == name]
        seeds = ["0"] if name == "greedy" else ["0", "1"]
        expected = Counter((qid, seed) for qid in ids for seed in seeds)
        require(Counter((r["qid"], r["seed"]) for r in group) == expected,
                "Missing or duplicate question/seed for " + name)
        counts = Counter(r["label"] for r in group)
        for field in item:
            if field not in ("setting", "pass_rate_%", "avg_words"):
                require(counts[field] == int(item[field]), "Label mismatch for " + name)
        rate = 100 * counts["correct"] / len(group)
        words = sum(len(r["answer"].split()) for r in group) / len(group)
        require(rate == float(item["pass_rate_%"]) and round(words) == float(item["avg_words"]),
                "Summary mismatch for " + name)
        scores[name] = rate
        passed = f"{counts['correct']}/{len(group)}"
        print(f"{name:<20} {passed:>7} {rate:>6.0f}% {words:>11.2f}")
    winner = max(scores, key=scores.get)
    require(list(scores.values()).count(scores[winner]) == 1, "Tie. Review ADR-001.")
    print("\nVerified 90 answers against the Week 11 summary.")
    print(f"Highest pass rate = {winner} ({scores[winner]:.0f}%)")
    require(winner == "greedy" and scores[winner] == 70,
            "Evidence has changed. Review ADR-001 before releasing.")
    return {"version": "v0.2", "setting": {"greedy": True}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Run one live Qwen answer")
    args = parser.parse_args()
    selected = evaluate()
    if not CONFIG.exists():
        CONFIG.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf-8")
    defaults = json.loads(CONFIG.read_text(encoding="utf-8"))
    require(defaults == selected, "defaults.json differs from the measured choice.")
    print("Checked defaults.json | greedy = true | do_sample = false")
    print("Decision recorded in ADR-001.md")
    if args.demo:
        from evidence.evalkit import load_golden, load_model, generate, label
        question = next(q for q in load_golden() if q["id"] == "q02")
        print("\nQuestion:", question["question"], flush=True)
        tokenizer, model = load_model()
        answer = generate(tokenizer, model, question["question"], defaults["setting"])
        print("Answer:", answer)
        print("Automatic label:", label(question, answer))


if __name__ == "__main__":
    main()
