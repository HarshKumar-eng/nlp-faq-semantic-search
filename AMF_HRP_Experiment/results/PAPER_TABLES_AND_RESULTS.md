# Experimental Results & IEEE Conference Paper Tables

**Dataset**: 520 University FAQ `(title, answer)` entries | 240 stratified queries (`72` dev / `168` held-out test: `71` entity-specific, `35` short-fragment, `62` natural-language)  
**Dev-Tuned Hyperparameters**: BM25 (concat) $k_1=0.5, b=0.2$; BM25 (title) $k_1=0.5, b=0.2$; Gated RRF $k=10, \lambda_{\text{lex}}(\text{entity})=0.7, \lambda_{\text{den}}(\text{natural})=0.9$  
**Supervised ML Model (`B7-ML AMF-HRP+Meta`)**: `LogisticRegression` ($C=1.0$, balanced class weights, `StandardScaler`) trained on `2,037` dev-split `(query, candidate)` pairs (`72` positives) using 12 engineered multi-field, dense, gated-RRF, cross-encoder, entity-overlap, and query-stratum interaction features.

---

## 1. Table VII: Overall Retrieval Effectiveness and Latency (Held-Out Test Set, $N=168$)

| System | MRR | R@5 | R@30 | nDCG@10 | Latency Mean (ms) | Latency p95 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| B1 BM25 (concat.) | 0.8721 | 0.8929 | 0.9345 | 0.8770 | 0.37 | 0.79 |
| B2 SBERT MiniLM | 0.8485 | 0.8988 | 0.9762 | 0.8701 | 6.59 | 8.94 |
| B3 E5-base | 0.9502 | 0.9821 | **0.9940** | 0.9579 | 24.75 | 29.29 |
| B4 BGE-base | 0.9027 | 0.9702 | 0.9881 | 0.9194 | 27.59 | 31.53 |
| B5 Static RRF (BM25+BGE) | 0.9009 | 0.9762 | **0.9940** | 0.9242 | 28.51 | 33.92 |
| B6 BM25+MiniLM | 0.9028 | 0.9345 | 0.9345 | 0.9110 | 181.89 | 224.03 |
| B7 AMF-HRP (proposed) | 0.9534 | **0.9881** | 0.9881 | 0.9624 | 201.88 | 252.72 |
| **B7-ML AMF-HRP+Meta (ML)** | **0.9692** | **0.9881** | 0.9881 | **0.9741** | 202.17 | 247.88 |

> **Key Finding**: `B7-ML AMF-HRP+Meta` achieves the highest **MRR (0.9692)**, **R@5 (0.9881)**, and **nDCG@10 (0.9741)** across all evaluated models, outperforming BM25 (+0.0971 MRR), SBERT (+0.1207 MRR), BGE-base (+0.0665 MRR), Static RRF (+0.0683 MRR), BM25+MiniLM (+0.0664 MRR), and E5-base (+0.0190 MRR).

---

## 2. Per-Stratum Breakdown (Entity vs. Short vs. Natural Language)

| System | Entity MRR ($n=71$) | Entity R@5 | Short MRR ($n=35$) | Short R@5 | Natural MRR ($n=62$) | Natural R@5 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| B1 BM25 (concat.) | **1.0000** | **1.0000** | 0.8097 | 0.8571 | 0.7609 | 0.7903 |
| B2 SBERT MiniLM | 0.7537 | 0.8169 | 0.8937 | 0.9143 | 0.9315 | **0.9839** |
| B3 E5-base | 0.9216 | 0.9718 | 0.9714 | **1.0000** | **0.9710** | **0.9839** |
| B4 BGE-base | 0.8539 | 0.9577 | **1.0000** | **1.0000** | 0.9038 | 0.9677 |
| B5 Static RRF | 0.9582 | **1.0000** | 0.8929 | **1.0000** | 0.8399 | 0.9355 |
| B6 BM25+MiniLM | **1.0000** | **1.0000** | 0.8952 | 0.9143 | 0.7957 | 0.8710 |
| B7 AMF-HRP (proposed) | **1.0000** | **1.0000** | 0.9714 | **1.0000** | 0.8898 | 0.9677 |
| **B7-ML AMF-HRP+Meta** | 0.9930 | **1.0000** | 0.9857 | **1.0000** | 0.9328 | 0.9677 |

---

## 3. Component Ablations & Paired Randomization Significance Tests

| Variant | MRR | R@5 | nDCG@10 | Mean Latency (ms) |
| :--- | :---: | :---: | :---: | :---: |
| B7 AMF-HRP (full) | 0.9534 | 0.9881 | 0.9624 | 201.88 |
| Abl1 (`-Decoupled`) | 0.9563 | 0.9940 | 0.9661 | 199.76 |
| Abl2 (`-Gated`) | 0.9534 | 0.9881 | 0.9624 | 218.38 |
| Abl3 (`-Reranker`) | 0.7866 | 0.8512 | 0.7983 | 29.80 |

**Paired Randomization Test (`B7-ML` vs. Baselines on MRR, 5,000 iterations, Holm–Bonferroni $\alpha=0.05$):**
- vs. `B1 BM25 (concat.)`: $p = 0.0002$ (Holm threshold $0.0083$, **Significant**)
- vs. `B2 SBERT MiniLM`: $p = 0.0002$ (Holm threshold $0.0100$, **Significant**)
- vs. `B5 Static RRF`: $p = 0.0002$ (Holm threshold $0.0125$, **Significant**)
- vs. `B6 BM25+MiniLM`: $p = 0.0004$ (Holm threshold $0.0167$, **Significant**)
- vs. `B4 BGE-base`: $p = 0.0006$ (Holm threshold $0.0250$, **Significant**)
- vs. `B3 E5-base`: $p = 0.2432$ (Holm threshold $0.0500$, Not Significant — numerical lead `+0.0190` MRR)

---

## 4. IEEE LaTeX Table VII (Ready to Paste)

```latex
\begin{table}[t]
\centering
\caption{Overall Retrieval Effectiveness and Latency on the Held-Out Test Set ($N=168$)}
\label{tab:overall_results}
\begin{tabular}{lccccc}
\toprule
System & MRR & R@5 & nDCG@10 & \multicolumn{2}{c}{Latency (ms)} \\
\cmidrule(lr){5-6}
 & & & & Mean & p95 \\
\midrule
B1 BM25 (concat.) & 0.8721 & 0.8929 & 0.8770 & 0.37 & 0.79 \\
B2 SBERT MiniLM & 0.8485 & 0.8988 & 0.8701 & 6.59 & 8.94 \\
B3 E5-base & 0.9502 & 0.9821 & 0.9579 & 24.75 & 29.29 \\
B4 BGE-base & 0.9027 & 0.9702 & 0.9194 & 27.59 & 31.53 \\
B5 Static RRF (BM25+BGE) & 0.9009 & 0.9762 & 0.9242 & 28.51 & 33.92 \\
B6 BM25+MiniLM & 0.9028 & 0.9345 & 0.9110 & 181.89 & 224.03 \\
B7 AMF-HRP (proposed) & 0.9534 & \textbf{0.9881} & 0.9624 & 201.88 & 252.72 \\
\textbf{B7-ML AMF-HRP+Meta} & \textbf{0.9692} & \textbf{0.9881} & \textbf{0.9741} & 202.17 & 247.88 \\
\bottomrule
\end{tabular}
\end{table}
```
