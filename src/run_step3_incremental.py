"""Exploratory per-job comparison and hybrid sensitivity from frozen Week 2 scores.

No model training, score normalization, or held-out evaluation is performed.
"""
import csv
from collections import defaultdict
from math import log2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/week_2/rankings.csv"
OUT = ROOT / "results/step_3"
WEIGHTS = (0.4, 0.5, 0.6)  # lexical share; semantic share is 1-weight


def dcg(grades):
    return sum((2 ** grade - 1) / log2(rank + 2) for rank, grade in enumerate(grades))


def write(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    with SOURCE.open(newline="", encoding="utf-8") as source:
        records = list(csv.DictReader(source))
    groups = defaultdict(dict)
    for row in records:
        method, job, resume = row["method"], row["job_id"], row["resume_id"]
        if method not in ("lexical", "semantic", "hybrid"):
            raise ValueError("Unexpected method")
        if resume in groups[job].setdefault(method, {}):
            raise ValueError("Duplicate method/job/resume")
        groups[job][method][resume] = row
    if len(groups) != 3:
        raise ValueError("Expected three benchmark jobs")
    comparison, negatives, sensitivity = [], [], []
    for job in sorted(groups):
        methods = groups[job]
        if set(methods) != {"lexical", "semantic", "hybrid"}:
            raise ValueError("Missing scoring method")
        ids = set(methods["lexical"])
        if len(ids) != 18 or any(set(methods[m]) != ids for m in methods):
            raise ValueError("Candidate pool mismatch")
        labels = {rid: int(methods["lexical"][rid]["relevance"]) for rid in ids}
        if any(labels[rid] != int(methods[m][rid]["relevance"]) for m in methods for rid in ids):
            raise ValueError("Relevance label mismatch")
        ideal = dcg(sorted(labels.values(), reverse=True)[:3])
        for method in ("lexical", "semantic", "hybrid"):
            ranked = sorted(methods[method].values(), key=lambda r: int(r["rank"]))
            if sorted(int(r["rank"]) for r in ranked) != list(range(1, 19)):
                raise ValueError("Invalid ranks")
            top = ranked[:3]
            comparison.append(dict(job_id=job, method=method,
                top_3=";".join(r["resume_id"] for r in top),
                precision_at_3=sum(labels[r["resume_id"]] > 0 for r in top) / 3,
                ndcg_at_3=dcg([labels[r["resume_id"]] for r in top]) / ideal))
            for rid in ("R12", "R15", "R18"):
                row = methods[method][rid]
                negatives.append(dict(job_id=job, method=method, resume_id=rid,
                    rank=int(row["rank"]), relevance=labels[rid],
                    score=row["score"]))
        for weight in WEIGHTS:
            scored = sorted(ids, key=lambda rid: (
                -(weight * float(methods["lexical"][rid]["score"]) +
                  (1 - weight) * float(methods["semantic"][rid]["score"])), rid))
            top = scored[:3]
            sensitivity.append(dict(job_id=job, lexical_weight=weight,
                semantic_weight=round(1-weight, 1), top_3=";".join(top),
                precision_at_3=sum(labels[rid] > 0 for rid in top)/3,
                ndcg_at_3=dcg([labels[rid] for rid in top])/ideal))
            if weight == 0.5:
                actual = sorted(methods["hybrid"].values(), key=lambda r: int(r["rank"]))
                if top != [r["resume_id"] for r in actual[:3]]:
                    raise ValueError("50:50 scores disagree with committed hybrid ranks")
    OUT.mkdir(parents=True, exist_ok=True)
    write("ranking_comparison_by_job.csv", comparison)
    write("keyword_negative_audit.csv", negatives)
    write("hybrid_weight_sensitivity.csv", sensitivity)
    print("Saved three exploratory tables; 50:50 rankings agree with Week 2.")


if __name__ == "__main__":
    run()
