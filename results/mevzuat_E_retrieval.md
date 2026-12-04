# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: off
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.75 [0.68–0.82] | 0.64 [0.57–0.72] | g002, g005, g011, g013, g017, g020, g029, g035, g038, g041, g047, g050, g058, g068, g071 … (+20) |
| dense | 0.79 [0.72–0.85] | 0.64 [0.58–0.71] | g002, g003, g005, g008, g013, g020, g038, g047, g050, g061, g066, g071, g074, g078, g083 … (+15) |
| hybrid | 0.83 [0.77–0.89] | 0.71 [0.64–0.77] | g002, g005, g011, g013, g020, g038, g047, g050, g071, g078, g083, g086, g108, g115, g119 … (+9) |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.93 [0.86–0.99] | 0.36 [0.22–0.49] | 0.95 [0.86–1.00] |
| dense | 0.88 [0.80–0.95] | 0.58 [0.42–0.71] | 0.91 [0.77–1.00] |
| hybrid | 0.92 [0.85–0.97] | 0.62 [0.49–0.76] | 0.95 [0.86–1.00] |
