---
title: Türkçe Doküman Asistanı
emoji: 📄
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 6.32.0
python_version: "3.11"
app_file: app.py
pinned: false
license: mit
short_description: RAG over Turkish labour and data-protection law
---

# Türkçe Doküman Asistanı

Ask questions about **4857 sayılı İş Kanunu** and **6698 sayılı KVKK** in everyday Turkish. Every answer cites the exact article it is based on, and the assistant says so when the laws do not answer the question.

Hybrid retrieval (BM25 + multilingual-e5) with adaptive query rewriting, answered by Gemini. On a 159-question benchmark the accuracy is 91% (89% with an independent judge), with no invented answers.

Code, evaluation and experiments: [github.com/ikra-kslglu/turkish-doc-assistant](https://github.com/ikra-kslglu/turkish-doc-assistant)

*Demo only, not legal advice.*
