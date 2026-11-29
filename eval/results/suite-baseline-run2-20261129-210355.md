# RAHBAR Part B suite  2026-11-29 21:03
golden: 33 questions (27 answerable, 6 unanswerable, 6 hard) · embed nomic-embed-text · judge llama3.2:3b · page tolerance 0

| level | metric | run 1
|---|---|---|
| module | paraphrase_cosine_mean | 0.7653 |
| module | unrelated_cosine_mean | 0.3482 |
| module | cosine_gap | 0.4171 |
| module | embed_ms_per_chunk | 392.7 |
| module | determinism_max_abs_diff | 0 |
| component | recall@3 | 0.9762 |
| component | recall@5 | 1 |
| component | mrr | 0.8571 |
| component | ndcg@5 | 0.8955 |
| component_typos | recall@3 | - |
| component_typos | recall@5 | - |
| component_typos | mrr | - |
| component_typos | ndcg@5 | - |
| end_to_end | faithfulness | 0.6364 |
| end_to_end | faithfulness_judged | 22 |
| end_to_end | abstention_correctness | 0.8333 |
| end_to_end | false_abstention_rate | 0.1852 |
| end_to_end | citation_validity | 1 |
| end_to_end | latency_p50_s | 73.86 |
| end_to_end | latency_p95_s | 113.66 |
| end_to_end | cached_answers | 0 |
| hard_only | recall@5 | 1 |
| hard_only | mrr | 0.8667 |

Noise test skipped (--no-noise).
