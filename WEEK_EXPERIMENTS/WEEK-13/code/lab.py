"""Experiment 13 | Compare three retrieval methods on the same course material."""
import argparse
import csv
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = "sentence-transformers/all-MiniLM-L6-v2"
STOP = set("a an the to from into at of for on in with and or do does i we is am are can "
           "which why how where when what me my that it its be by us you them".split())


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def sparse_scores(passages, questions):
    # Fit document frequencies on the course passages only.
    docs = [Counter(tokens(p)) for p in passages]
    n = len(docs)
    df = Counter(t for d in docs for t in d)
    avg_len = sum(d.total() for d in docs) / n
    if not avg_len:
        raise ValueError("The course passages must contain searchable words.")

    def unit_tfidf(counts):
        weights = {t: f * (1 + math.log((n + 1) / (df[t] + 1)))
                   for t, f in counts.items() if t in df}
        norm = math.sqrt(sum(v*v for v in weights.values())) or 1
        return {t: v / norm for t, v in weights.items()}

    # Okapi BM25 with positive IDF and document length normalisation.
    def bm25(query, doc, k1=1.5, b=0.75):
        adjust = k1 * (1 - b + b * doc.total() / avg_len)
        score = 0.0
        for t in query:
            idf = math.log1p((n - df[t] + 0.5) / (df[t] + 0.5))
            score += idf * doc[t] * (k1 + 1) / (doc[t] + adjust)
        return score

    vectors = [unit_tfidf(d) for d in docs]
    tf_rows, bm_rows = [], []
    for question in questions:
        terms = Counter(tokens(question))
        q = unit_tfidf(terms)
        tf_rows.append([sum(v * d.get(t, 0) for t, v in q.items()) for d in vectors])
        bm_rows.append([bm25(terms, d) for d in docs])
    return {"TF-IDF": tf_rows, "BM25": bm_rows}


def dense_scores(passages, questions):
    from sentence_transformers import SentenceTransformer
    # CPU is sufficient for this small dataset on a Mac.
    model = SentenceTransformer(MODEL, device="cpu")
    vectors = model.encode(passages + questions, normalize_embeddings=True,
                           convert_to_numpy=True, show_progress_bar=False)
    split = len(passages)
    print("Document embeddings:", vectors[:split].shape)
    # Dot products of unit vectors equal cosine similarities.
    return (vectors[split:] @ vectors[:split].T).tolist()


def rank(scores, sparse):
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    # No shared terms means no lexical result, not a win for the first passage.
    return [i for i in order if not sparse or scores[i] > 0]


def evaluate(methods, docs, queries):
    summary, details = [], []
    for name, matrix in methods.items():
        ranks = []
        for q, scores in zip(queries, matrix, strict=True):
            order = rank(scores, name in ("TF-IDF", "BM25"))
            ids = [docs[i]["id"] for i in order]
            gold = q["expected"]
            r = ids.index(gold) + 1 if gold in ids else 0
            ranks.append(r)
            details.append(dict(id=q["id"], kind=q["kind"], question=q["query"],
                                method=name, expected=gold, rank=r or "miss",
                                top3=" / ".join(ids[:3]) or "No match",
                                best=docs[order[0]]["title"] if order else "No match",
                                score=round(scores[order[0]], 5) if order else ""))
        n = len(ranks)
        summary.append(dict(method=name, hit1=sum(r == 1 for r in ranks) / n,
                            hit3=sum(0 < r <= 3 for r in ranks) / n,
                            mrr=sum(1/r for r in ranks if r) / n,
                            ndcg3=sum(1/math.log2(r+1) for r in ranks if 0 < r <= 3) / n))
    return summary, details


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sparse-only", action="store_true", help="Offline two-method check")
    parser.add_argument("--query", help="Also search for your own question")
    args = parser.parse_args()
    docs, queries = read_csv("course.csv"), read_csv("queries.csv")
    ids = {d["id"] for d in docs}
    if not docs or not queries or len(ids) != len(docs) or any(q["expected"] not in ids for q in queries):
        raise SystemExit("Check the passage IDs in course.csv and expected IDs in queries.csv.")
    passages = [d["passage"] for d in docs]
    questions = [q["query"] for q in queries]
    if args.query:
        questions.append(args.query)
    print(f"Experiment 13 | {len(docs)} passages | {len(queries)} test questions")
    methods = sparse_scores(passages, questions)
    if not args.sparse_only:
        print("Loading", MODEL, "(first run needs internet)...", flush=True)
        try:
            methods["Sentence Transformers"] = dense_scores(passages, questions)
        except (ImportError, OSError, RuntimeError) as error:
            raise SystemExit(f"Could not load MiniLM. Check internet and run bash run.sh again.\n{error}")
    if args.query:
        print("\nYour question:", args.query)
        for name, matrix in methods.items():
            scores = matrix.pop()
            order = rank(scores, name in ("TF-IDF", "BM25"))
            print(name, "->", docs[order[0]]["passage"] if order else "No match")
    summary, details = evaluate(methods, docs, queries)
    folder = ROOT / ("preview" if args.sparse_only else "results")
    folder.mkdir(exist_ok=True)
    write_csv(folder / "summary.csv", summary)
    write_csv(folder / "rankings.csv", details)
    print(f"\n{'Method':23} {'Hit@1':>8} {'Hit@3':>8} {'MRR':>7} {'NDCG@3':>8}")
    for s in summary:
        print("{method:23} {hit1:8.2%} {hit3:8.2%} {mrr:7.3f} {ndcg3:8.3f}".format(**s))
    from report import make_report
    make_report(folder, docs, queries, summary, details, MODEL if not args.sparse_only else None)
    print("\n" + ("Two-method preview only" if args.sparse_only else "Experiment 13 complete"))
    print("Saved", folder / "report.html")


if __name__ == "__main__":
    main()
