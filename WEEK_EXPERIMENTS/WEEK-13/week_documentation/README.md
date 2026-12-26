# Experiment 13 · Embeddings lab

**Generative AI and AI Platform Engineering · 25CS2207E**

## Aim

Compare Sentence Transformers, TF-IDF and BM25 on identical course questions.
Measure whether each method retrieves the passage that answers the question.

## Run on macOS

1. Unzip the project. In Terminal, type `cd ` with a space, drag the extracted Experiment-13 folder into Terminal and press Return.
2. Run `bash run.sh`. It creates a local Python 3.12 virtual environment, installs the packages, downloads the public MiniLM model and opens a report. Keep the internet connected on the first run. No API key or model training is required.
3. Check that all three methods appear in the table and that Terminal prints **Experiment 13 complete**.
4. Try `bash run.sh --query "Why do adjacent passages share a few words?"`. This prints each method's first result in Terminal. The extra question does not change the benchmark scores.

If Python 3.12 is missing and you use Homebrew, run `brew install python@3.12`.
If a download fails, reconnect and run `bash run.sh` again. For an offline check, use `bash run.sh --sparse-only`. The two-method check goes into preview/ and does not complete the experiment.

### Manual commands for the lab record

Run these from inside the project folder as an alternative to the script.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python lab.py
open results/report.html
```

## Procedure

1. Read course.csv. It contains 12 original summaries of topics in the 25CS2207E CO-3 lecture notes, including retrieval, RAG, chunking and ranking metrics. These are practice passages. Only the passage text is indexed.
2. Inspect queries.csv. It contains eight keyword questions and eight paraphrases. Each has a manually selected target passage ID. If your lecturer provides a different set, replace the rows in both CSV files, keep their headers and use one valid target ID per question. Quote fields that contain commas.
3. For TF-IDF, count terms, apply smoothed inverse document frequency and compare unit vectors by cosine similarity. For BM25, use the same lowercase tokens and stop words, positive IDF, k1 = 1.5 and b = 0.75. BM25 limits gains from repeating words and adjusts for passage length.
4. For Sentence Transformers, encode the unmodified text with sentence-transformers/all-MiniLM-L6-v2 on CPU. Compare unit embeddings using cosine similarity.
5. Rank passages by descending score. Ties follow input order. The two keyword methods omit zero-score passages. Dense retrieval ranks all passages without a cutoff.
6. Compare the rank of each target. Hit@1 and Hit@3 are the fractions of questions answered by the first result or first three results respectively. MRR averages 1/rank. With one target, NDCG@3 averages 1/log2(rank + 1) for ranks 1 through 3. A missing target scores zero. Compare rankings and metrics across methods, as raw scores have different scales.

## What to record

- Screenshot the Terminal summary and the report's question-type breakdown.
- Compare Q02 (BM25 and document length) with Q09 (splitting a PDF). Identify which passage each method ranked first and where the target appeared.
- Write an observation using your actual run. For example, “For Q09 the target was D09. TF-IDF placed it at ___, BM25 at ___ and MiniLM at ___. The word PDF also occurs in the document-cleaning passage.”
- Save results/summary.csv, results/rankings.csv and results/report.html. You can print the report to PDF with Command-P. Rerunning replaces those results.
- Limit your conclusion to the 16 questions. Some paraphrases contain few matching terms and other passages may also be helpful.

Model card: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
