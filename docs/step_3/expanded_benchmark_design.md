# Expanded benchmark design

## Purpose
Extend the diagnostic coverage of the frozen three-job, 18-resume benchmark without using its observed results as independent evaluation evidence. Retain the original benchmark as a development reference.

## Proposed scenarios
Use three new job descriptions in adjacent but distinct role families: business intelligence reporting, software quality assurance and systems operations support. Construct six fictional resumes per family, for 18 new candidates and 54 fully graded job-resume pairs. Include direct qualification coverage, paraphrased equivalent experience, partial coverage, transferable experience, keyword-heavy explicit negatives and unrelated experience in each family. All candidates must be evaluated against all three jobs; scenario categories do not automatically determine relevance grades.

## Relevance assessment
Retain grades 0 (no substantive coverage), 1 (partial coverage) and 2 (substantial task and tool coverage). Record a rationale for every pair based on demonstrated experience rather than keyword presence alone. Distinguish explicit absence of experience from missing information. Seek an independent reviewer before scoring; if unavailable, identify judgments as author-assigned. Freeze input files, labels and hashes before generating scores.

## Experimental separation
Use the original benchmark for development-only weight sensitivity. Do not select weights using the new evaluation results. Retain TF-IDF, pretrained MiniLM, the equal-weight hybrid, deterministic candidate ordering by resume ID for ties, and the original precision and NDCG definitions. Fit lexical vocabulary and IDF on the new candidate collection only, as in the original collection-based method. Report K=3 as primary and K=1 and 5 as secondary diagnostics. Report per-job and macro results separately from the original benchmark.

## Status and limitations
This is a proposed design, not a constructed dataset or executed experiment. The role families and scenario counts are design choices intended to remain manageable. Synthetic examples and author-assigned labels cannot establish real hiring effectiveness. Dataset construction, label review, protocol freeze and execution remain pending.
