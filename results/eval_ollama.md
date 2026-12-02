# Evaluation results

- Questions: 25
- Chunks: 13 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.86 | 0.72 | q05, q14, q17 |
| dense | 0.90 | 0.71 | q07, q17 |
| hybrid | 0.95 | 0.85 | q17 |

## Answers (ollama:qwen3:4b-instruct, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy (answerable) | 0.86 |
| Citation accuracy (answerable) | 0.86 |
| Correct refusals (unanswerable) | 1.00 |
| False refusals | 3 |
| Mean latency | 4.2 s |

### Failures

- **q07** Başka bir ülkeden ne kadar süre çalışmama izin var?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **q11** Müşteri dosyalarını ChatGPT gibi bir araca yükleyebilir miyim?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **q17** Zamlar hangi ay maaşa yansıyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
