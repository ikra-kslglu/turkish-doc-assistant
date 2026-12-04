# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: on (adaptive: only below 0.7 stem coverage)
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.87 [0.82–0.92] | 0.75 [0.69–0.81] | g003, g011, g013, g017, g020, g035, g038, g041, g050, g071, g078, g108, g124, g133, g134 … (+3) |
| dense | 0.83 [0.77–0.89] | 0.69 [0.63–0.76] | g003, g008, g020, g029, g032, g036, g038, g050, g061, g063, g066, g078, g082, g083, g115 … (+9) |
| hybrid | 0.90 [0.85–0.95] | 0.78 [0.72–0.83] | g003, g013, g020, g029, g038, g041, g050, g078, g083, g134, g138, g139, g147, g165 |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.95 [0.89–0.99] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| dense | 0.86 [0.78–0.93] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| hybrid | 0.93 [0.86–0.99] | 0.82 [0.71–0.93] | 0.95 [0.86–1.00] |
