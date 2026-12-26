"""Create a standalone, printable HTML report using the measured rankings."""
from html import escape as esc


def make_report(folder, docs, queries, summary, details, model):
    title = "Course material search" if model else "Keyword search preview"
    subtitle = esc(model) if model else "Offline check only · Sentence Transformers has not run"
    out = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Experiment 13 | {title}</title>
<style>
body{{margin:42px auto;padding:0 5%;max-width:960px;font:16px/1.5 -apple-system,Arial,sans-serif;color:#182e42}}
header{{border-top:5px solid #116860;padding-top:24px}}
small{{color:#116860;font-weight:650;letter-spacing:1px}}
h1{{font-size:clamp(29px,5vw,46px);letter-spacing:-1.5px;margin:8px 0}}
h2{{margin:32px 0 8px}}p{{margin:8px 0 16px;color:#42596b}}
table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{text-align:left;padding:9px 7px;border-bottom:1px solid #dae2e8}}
th{{background:#edf4f3;color:#234c4b;font-size:14px}}
article,tr{{break-inside:avoid}}article{{padding:17px 0}}article p{{margin:3px 0 8px;font-size:14px}}
div{{overflow:auto}}.good{{color:#076e50;font-weight:bold}}.miss{{color:#974210}}
@media print{{body{{font-size:11px;padding:0;margin:0}}th,article p{{font-size:11px}}td,th{{padding:5px}}div{{overflow:visible}}h2{{break-after:avoid}}}}
</style><header><small>25CS2207E &nbsp; / &nbsp; EXPERIMENT 13</small>
<h1>{title}</h1><p>{len(docs)} course passages · {len(queries)} labelled queries · {subtitle}</p></header>
<h2>Retrieval results</h2><div><table><tr><th>Method</th><th>Hit@1</th><th>Hit@3</th><th>MRR</th><th>NDCG@3</th></tr>"""]
    for s in summary:
        out.append("<tr><td>{method}</td><td>{hit1:.2%}</td><td>{hit3:.2%}</td><td>{mrr:.3f}</td><td>{ndcg3:.3f}</td></tr>".format(**s))
    out.append("""</table></div><p>Hit@1 and Hit@3 count how often the target appears first or in the top three.
MRR rewards earlier matches across the full ranking. NDCG@3 gives more credit to earlier hits in the first three.
Each question has one target. Higher values are better on this set.</p>
<h2>First place by question type</h2><div><table><tr><th>Question type</th>""")
    for s in summary:
        out.append(f'<th>{s["method"]}</th>')
    out.append("</tr>")
    for kind in dict.fromkeys(q["kind"] for q in queries):
        out.append(f"<tr><td>{esc(kind.title())}</td>")
        for s in summary:
            rows = [r for r in details if r["method"] == s["method"] and r["kind"] == kind]
            out.append(f'<td>{sum(r["rank"] == 1 for r in rows)} / {len(rows)}</td>')
        out.append("</tr>")
    out.append("""</table></div><h2>Question review</h2>
<p>Read each row from left to right. A keyword search with no matching words returns no results.
Compare ranks across methods because the raw scores use different scales.</p>""")
    lookup = {d["id"]:d for d in docs}
    for q in queries:
        target = lookup[q["expected"]]
        out.append(f"""<article><b>{esc(q['id'])} · {esc(q['query'])}</b>
<p>Target {esc(target['id'])} · {esc(target['title'])} &nbsp; / &nbsp; {esc(q['kind'])}</p>
<div><table><tr><th>Method</th><th>Top three IDs</th><th>First result</th><th>Target rank</th></tr>""")
        for r in details:
            if r["id"] == q["id"]:
                style = "good" if r["rank"] == 1 else "miss"
                out.append(f"""<tr><td>{r['method']}</td><td>{esc(r['top3'])}</td>
<td>{esc(r['best'])}</td><td class="{style}">{r['rank']}</td></tr>""")
        out.append("</table></div></article>")
    out.append("<h2>Course passages</h2>")
    for d in docs:
        out.append(f"""<p><b>{esc(d['id'])} · {esc(d['title'])}</b><br>{esc(d['passage'])}</p>""")
    out.append("</html>")
    (folder / "report.html").write_text("".join(out), encoding="utf-8")
