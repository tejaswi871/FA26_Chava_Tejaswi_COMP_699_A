# Expanded lexical ranking analysis

The expanded TF-IDF baseline was reproduced from the frozen inputs. Macro Precision@3 is 0.666667 and macro NDCG@3 is 0.718919. Each job has one grade-zero resume in its top three.

| Job | Irrelevant resume | Rank | Limitation |
|---|---|---:|---|
| J4 | R23 | 2 | Course sales rather than hands-on reporting |
| J5 | R29 | 3 | Recruitment rather than software testing |
| J6 | R35 | 2 | Software marketing rather than systems operations |

These cases illustrate lexical overlap despite explicit absence of relevant practical experience. They do not establish that semantic or hybrid scoring resolves the problem. Labels are author-assigned and cross-family judgments are conservative. MiniLM inference and comparative analysis remain pending.

The development-only sensitivity script was rerun without changing the frozen equal-weight hybrid configuration. See results/step_3_expanded/lexical_metrics.csv and offline_validation.txt for the measured results and execution evidence.
