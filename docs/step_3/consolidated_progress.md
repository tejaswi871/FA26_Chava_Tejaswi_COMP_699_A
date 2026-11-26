# Step 3 research progress

## 1. Research scope
The frozen benchmark contains three jobs, 18 synthetic resumes and 54 graded pairs. TF-IDF, pretrained MiniLM and equal-weight hybrid scoring remain unchanged.

## 2. Completed analysis
Per-job ranking comparison, keyword-negative audit and hybrid sensitivity at lexical shares 0.4, 0.5 and 0.6 were completed using saved scores. No new embeddings or training were performed.

## 3. Findings
Macro precision@3 / NDCG@3: lexical 0.666667 / 0.724399; semantic 0.777778 / 0.823093; hybrid 0.666667 / 0.744880. Semantic improvement is concentrated in J2. The 40:60 and 50:50 hybrids share top-three results; 60:40 reduces NDCG to 0.724399. Keyword-heavy negatives remain a limitation.

## 4. Validation and reproducibility
Independent JavaScript recomputation of the 162 saved ranking rows passed 17 checks, including numerical agreement within 1e-8 for all three Step 3 CSV tables. See results/step_3/independent_validation.csv. Six Python regression test methods cover DCG, table reproduction, duplicates, label mismatches, invalid ranks and missing candidates. Run python src/run_step3_incremental.py and python -m unittest discover -s src -p 'test_step3_incremental.py' -v. The Python script and new tests have not yet been executed in a Python environment.

## 5. Limitations and next steps
Synthetic labels and a small benchmark limit generalization. Sensitivity is exploratory, not tuning or held-out evaluation. Complete Python execution and extend the benchmark with independent relevance judgments before drawing broader conclusions.
