# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: on (adaptive: only below 0.6 stem coverage)
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.86 [0.79–0.91] | 0.73 [0.67–0.79] | g003, g010, g011, g013, g017, g020, g035, g038, g041, g050, g058, g071, g078, g108, g124 … (+5) |
| dense | 0.82 [0.76–0.89] | 0.69 [0.63–0.75] | g003, g008, g013, g020, g029, g032, g036, g038, g050, g061, g063, g066, g078, g082, g083 … (+10) |
| hybrid | 0.89 [0.84–0.94] | 0.77 [0.71–0.82] | g003, g013, g020, g029, g038, g041, g050, g078, g083, g134, g138, g139, g147, g150, g165 |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.92 [0.85–0.97] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| dense | 0.85 [0.77–0.93] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| hybrid | 0.93 [0.86–0.99] | 0.80 [0.69–0.91] | 0.95 [0.86–1.00] |
