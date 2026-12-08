<div align="center">

<img src="assets/hero.svg" alt="Om Nawale, agentic AI engineer. A dithered ringed planet beside the name." width="100%">

<img src="assets/stats.svg" alt="125 offline eval tests, an 8-stage LangGraph pipeline, about 1 second cached repeat runs, 1.00 faithfulness on a 4-question Metis golden set." width="100%">

</div>

```text
om@nagpur ~ % cat now.txt

  building    Sage AI at Indian School of Founders: an 8-stage LangGraph
              pipeline that grades startup ideas by evidence, with every
              claim linked to a retrieved source
  studying    B.Tech CSE at IIIT Nagpur, class of 2027
  exploring   agent memory, hybrid retrieval, evals that catch regressions
```

<img src="assets/divider.svg" alt="" width="100%">

## projects

Click a card to open the repo.

<table>
  <tr>
    <td width="50%"><a href="https://github.com/omhome16/Metis"><img src="assets/card-metis.svg" alt="Metis: self-organizing knowledge library with hybrid RAG, graph boosting and cited answers" width="100%"></a></td>
    <td width="50%"><a href="https://github.com/omhome16/Iris"><img src="assets/card-iris.svg" alt="Iris: agent harness with swappable, measured components" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://github.com/omhome16/Xeno-AI--mini-CRM-agent"><img src="assets/card-xeno.svg" alt="Xeno AI: mini CRM agent for segmentation and campaigns" width="100%"></a></td>
    <td width="50%"><a href="https://github.com/omhome16/NeuroMem"><img src="assets/card-neuromem.svg" alt="NeuroMem: human-inspired persistent memory engine for LLMs" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://github.com/omhome16/lgg-MRI-medical-image-segmentation"><img src="assets/card-lgg.svg" alt="lgg-MRI: low-grade glioma segmentation with U-Net and attention U-Net" width="100%"></a></td>
    <td width="50%"><a href="https://github.com/omhome16/Hinglish-AI"><img src="assets/card-hinglish.svg" alt="Hinglish-AI: code-mixed Hindi-English conversational agent with voice" width="100%"></a></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://github.com/omhome16?tab=repositories"><img src="assets/card-biyoo.svg" alt="Biyoo" width="100%"></a></td>
    <td width="50%"><a href="https://github.com/omhome16?tab=repositories"><img src="assets/card-more.svg" alt="All repositories" width="100%"></a></td>
  </tr>
</table>

<img src="assets/divider.svg" alt="" width="100%">

## under the hood

Open any of these.

<details>
<summary><code>$ cat experience.log</code></summary>

<br>

**AI Intern, Indian School of Founders (Jul 2026 to present).** Sage AI, an evidence-graded idea-validation engine for founders and students.

- 8-stage LangGraph agent pipeline behind a FastAPI backend with SSE streaming.
- Model claims are linked to retrieved sources. Evidence-backed confidence replaces self-reported confidence, and anything unsupported is labeled "Unverified".
- Retrieval upgraded to hybrid dense-vector + BM25 with reciprocal rank fusion, over the ISF curriculum knowledge base.
- Rubric scoring moved into deterministic code (clamping, re-summing, verdict re-derivation) with a content-hashed cache. Repeat runs take about a second.
- 125-test offline evaluation suite over a golden set of 8 hand-labeled startup ideas across 8 sectors, used to regression-test every change.

</details>

<details>
<summary><code>$ ls ~/stack</code></summary>

```text
agentic    langgraph  langchain  mcp  tool-calling  agent-memory  guardrails  human-in-the-loop
llm        rag  hybrid-search  reranking  embeddings  context-engineering  lora  qlora  peft  vllm
evals      ragas  llm-as-judge  langsmith  tracing  cost/latency
backend    python  fastapi  async  postgres  pgvector  neo4j  redis  qdrant  faiss  docker  aws  ci/cd
ml         pytorch  transformers  scikit-learn  sql
```

</details>

<details>
<summary><code>$ ./diagrams --ascii</code></summary>

**How Metis answers a question**

```text
question
   |
   v
semantic cache --- hit (cosine >= 0.92, same corpus version) ---> replay, no LLM call
   | miss
   +--> pgvector similarity ---+
   |                           +--> reciprocal rank fusion --> graph neighbor boost
   +--> full-text search ------+                                      |
                                                                      v
answer with [1][2][3] <-- parent-context expansion <-- bge cross-encoder rerank
(streamed over SSE)
```

**How Xeno keeps AI-written SQL safe**

```text
LLM draft --> sqlglot AST --> SELECT only?
                              table allowlist?
                              one statement?
                              row limit?   --> read-only Postgres role --> result
```

</details>

<details>
<summary><code>$ cat education.txt</code></summary>

```text
IIIT Nagpur                      B.Tech, Computer Science & Engineering       expected May 2027
DeepLearning.AI x Stanford       Machine Learning Specialization (Andrew Ng)  Dec 2024 - Jan 2025
                                 supervised 99.83% / advanced algorithms 100% / unsupervised + RL 100%
```

</details>

<img src="assets/divider.svg" alt="" width="100%">

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/omhome16/omhome16/output/github-snake-dark.svg">
  <img alt="Contribution graph with a snake eating the commits" src="https://raw.githubusercontent.com/omhome16/omhome16/output/github-snake.svg" width="100%">
</picture>

<br>

<a href="mailto:omnawale160@gmail.com">omnawale160@gmail.com</a> &nbsp;/&nbsp; <a href="https://github.com/omhome16?tab=repositories">all repositories</a>

<sub>Every image on this page is generated: a grayscale scene, Bayer 8x8 ordered dithering, then SVG rects. Source in <code>tools/build_assets.py</code>.</sub>

</div>
