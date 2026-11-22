# Incremental research evidence — Tasks 1–3

**Project:** NLP-Based Resume–Job Alignment  
**Scope:** Exploratory analysis of the existing three-job, 18-resume synthetic benchmark. No new data, independent labels, model training, or held-out test was added.

## Task 1 — Per-job ranking comparison (completed)

The checked-in Week 2 rankings were compared at K=3, using fixed grades and the existing evaluation formula.

| Job | Lexical P@3 / NDCG@3 | Semantic P@3 / NDCG@3 | Hybrid P@3 / NDCG@3 |
| --- | --- | --- | --- |
| J1 | 0.6667 / 0.7039 | 0.6667 / 0.7039 | 0.6667 / 0.7039 |
| J2 | 0.6667 / 0.7039 | 1.0000 / 1.0000 | 0.6667 / 0.7654 |
| J3 | 0.6667 / 0.7654 | 0.6667 / 0.7654 | 0.6667 / 0.7654 |

The entire semantic-only macro improvement at K=3 comes from J2. The hybrid changes the ordering within J2's top three but does not remove its irrelevant result.

## Task 2 — Keyword-negative audit (completed for saved rankings)

The benchmark defines R12, R15, and R18 as keyword-heavy negatives: they mention relevant tools but lack the corresponding task experience. Their relevance grades are zero for every job.

- **R12, J1:** rank 2 under lexical, semantic, and hybrid.
- **R15, J2:** rank 2 under lexical, rank 5 under semantic, and rank 3 under hybrid.
- **R18, J3:** rank 3 under all three methods.

The observed scores/ranks show persistent lexical and semantic susceptibility to topical wording, especially R12 and R18. The scenario rationales explicitly identify missing practical experience; the ranking evidence alone does not prove a specific internal model mechanism. Full negative ranks for all jobs and methods are saved in `results/step_3/keyword_negative_audit.csv`.

## Task 3 — Hybrid-weight sensitivity (completed as exploratory recomputation)

Using the existing frozen lexical and semantic scores, weights were applied as `lexical_weight * lexical_score + (1 - lexical_weight) * semantic_score`. Rankings use descending score and resume-ID tie breaking. No fitting or new embeddings were performed.

| Lexical : semantic | Macro P@3 | Macro NDCG@3 | Observation |
| --- | ---: | ---: | --- |
| 40 : 60 | 0.6667 | 0.7449 | Same top three as 50:50 for all jobs |
| 50 : 50 | 0.6667 | 0.7449 | Reproduces committed hybrid top-three ranks |
| 60 : 40 | 0.6667 | 0.7244 | J2 places irrelevant R15 ahead of relevant R13 |

The observed weights do not outperform semantic-only scoring (macro P@3 0.7778; macro NDCG@3 0.8231). This is **sensitivity analysis on the same constructed benchmark**, not weight optimization or an unbiased estimate of future performance.

## Reproduction and files

- `src/run_step3_incremental.py`: standard-library script reading `results/week_2/rankings.csv` and writing the three Step 3 tables.
- `results/step_3/ranking_comparison_by_job.csv`: per-job metrics and top-three IDs.
- `results/step_3/keyword_negative_audit.csv`: R12/R15/R18 ranks across jobs and methods.
- `results/step_3/hybrid_weight_sensitivity.csv`: per-job results for 40:60, 50:50, and 60:40.

Run `python src/run_step3_incremental.py` from the repository root to regenerate the CSVs. The CSVs were computed from the committed rankings during this update; a separate fresh local Python run of the committed script has **not** been claimed. Existing Week 2 and Week 3 files were left unchanged.

**Remaining:** Task 4 (independent validation/tests) and Task 5 (consolidated five-section progress report) were not undertaken in this update.
