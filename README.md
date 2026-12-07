# Answer Retrieval from University FAQs Using Semantic Search
## Systematic Literature Review, Research Gap Identification, and Novelty Analysis

---

### Project Metadata
- **Project Title**: Answer Retrieval from University FAQs Using Semantic Search
- **Assigned Research Question**: *"How do dense retrieval methods compare with traditional lexical retrieval methods for university FAQ answer retrieval, and can hybrid fusion improve retrieval performance?"*
- **Target Metrics**: Mean Reciprocal Rank (MRR), Recall@5, nDCG@10, End-to-End Latency (ms)
- **Academic Domain**: Natural Language Processing & Information Retrieval
- **Author**: NLP Research Project Assistant

---

## 1. Project Directory Structure

The project repository is systematically structured according to the specification:

```
NLP_Research_Project/
│
├── Research_Papers/                               # Downloaded full-text PDFs (15 papers)
│   ├── Paper_01.pdf                               # Reimers & Gurevych (EMNLP 2019) - Sentence-BERT
│   ├── Paper_02.pdf                               # Karpukhin et al. (EMNLP 2020) - DPR
│   ├── Paper_03.pdf                               # Wang et al. (arXiv 2022) - E5 Embeddings
│   ├── Paper_04.pdf                               # Xiao et al. (arXiv 2023) - BGE / C-Pack
│   ├── Paper_05.pdf                               # Thakur et al. (NeurIPS 2021) - BEIR Benchmark
│   ├── Paper_06.pdf                               # Formal et al. (SIGIR 2021) - SPLADE
│   ├── Paper_07.pdf                               # Khattab & Zaharia (SIGIR 2020) - ColBERT
│   ├── Paper_08.pdf                               # Nogueira et al. (arXiv 2020) - MonoBERT Ranking
│   ├── Paper_09.pdf                               # Pradeep et al. (SIGIR 2021) - Mono-DuoT5 Pipeline
│   ├── Paper_10.pdf                               # Gao & Callan (EMNLP 2021) - Condenser Pre-training
│   ├── Paper_11.pdf                               # Wang et al. (NAACL 2022) - GPL Adaptation
│   ├── Paper_12.pdf                               # Robertson & Zaragoza (FnTIR 2009) - BM25 Framework
│   ├── Paper_13.pdf                               # Cormack et al. (SIGIR 2009) - Reciprocal Rank Fusion
│   ├── Paper_14.pdf                               # Saha et al. (arXiv 2024) - University FAQ Retrieval
│   └── Paper_15.pdf                               # Sakata et al. (EACL 2021) - Q-Q & Q-A FAQ Retrieval
│
├── Individual_Analysis/                           # Rigorous critical analysis for every paper
│   ├── Paper_01_Analysis.md
│   ├── Paper_02_Analysis.md
│   ├── ...
│   └── Paper_15_Analysis.md
│
├── Comparative_Analysis/                          # Cross-paper syntheses & quantitative matrix
│   ├── Research_Gap_Matrix.xlsx                   # Formatted Excel sheet (15 columns x 15 papers)
│   └── Research_Paper_Comparison.md               # Comparative analysis across 4 dimensions
│
├── Final_Report/                                  # Executive publication deliverables
│   ├── Top_5_Research_Gaps_and_Novelty.pdf        # Publication-ready PDF report
│   └── References.bib                             # Complete BibTeX reference entries
│
└── README.md                                      # Documentation & methodology guide
```

---

## 2. Research Methodology and Paper Selection

The 15 research papers were curated to represent the full theoretical and practical spectrum required to answer our core research question:

1. **Foundational Lexical Retrieval**: [Robertson & Zaragoza (2009)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_12_Analysis.md) provides the rigorous probabilistic formulation of term saturation and document length normalization in Okapi BM25.
2. **Dense Bi-Encoder Semantic Search**: [Reimers & Gurevych (2019)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_01_Analysis.md) (Sentence-BERT), [Karpukhin et al. (2020)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_02_Analysis.md) (DPR), [Wang et al. (2022)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_03_Analysis.md) (E5), and [Xiao et al. (2023)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_04_Analysis.md) (BGE) establish dense vector bi-encoder capabilities and limitations.
3. **Sparse Neural & Late Interaction**: [Formal et al. (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_06_Analysis.md) (SPLADE) and [Khattab & Zaharia (2020)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_07_Analysis.md) (ColBERT) represent neural term expansion and token-level late interaction.
4. **Second-Stage Neural Reranking**: [Nogueira et al. (2020)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_08_Analysis.md) (MonoBERT) and [Pradeep et al. (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_09_Analysis.md) (Mono-DuoT5) address multi-stage candidate reranking and latency trade-offs.
5. **Pre-training & Unsupervised Domain Adaptation**: [Gao & Callan (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_10_Analysis.md) (Condenser) and [Wang et al. (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_11_Analysis.md) (GPL) address dense retriever representation alignment and zero-shot adaptation.
6. **Cross-Domain Evaluation**: [Thakur et al. (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_05_Analysis.md) (BEIR) proves the out-of-domain fragility of dense models and the exceptional baseline resilience of BM25.
7. **Hybrid Rank Fusion**: [Cormack et al. (2009)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_13_Analysis.md) formulates scale-invariant Reciprocal Rank Fusion (RRF).
8. **Institutional FAQ Retrieval**: [Saha et al. (2024)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_14_Analysis.md) provides direct peer empirical benchmarking on university administrative FAQs, and [Sakata et al. (2021)](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/Paper_15_Analysis.md) formalizes asymmetric Query-Question and Query-Answer dual modeling.

---

## 3. Top 5 Research Gaps and Proposed Novelties

The candidate research gaps were evaluated using a weighted multi-criteria academic ranking scheme:
- **Originality & Novelty**: 25%
- **Research Significance**: 25%
- **Relevance to University FAQ Search**: 20%
- **Technical Feasibility**: 15%
- **Experimental Testability**: 15%

### Ranked Summary of Top 5 Gaps:
1. **Adaptive Confidence-Gated Hybrid Fusion (ACGHF) - Score: 96.5/100**
   - *Problem*: Static RRF ($k=60$) or linear interpolation ($\alpha=0.5$) treats all queries identically, failing when queries contain exact alphanumeric course codes (where BM25 excels) or conceptual phrasing (where Dense excels).
   - *Proposed Novelty*: Dynamic query inspection adjusting fusion weights based on detected entity presence and token entropy.
2. **Decoupled Asymmetric Multi-Field Retrieval (DAMFR) - Score: 96.0/100**
   - *Problem*: Concatenating FAQ Question and Answer into a single block dilutes title keywords and conflates symmetric question similarity with asymmetric answer relevance.
   - *Proposed Novelty*: Index FAQ Question titles exclusively with BM25 and FAQ Answer bodies with Dense Bi-encoders (BGE/E5), merging candidates via RRF at sub-20ms latency.
3. **Budget-Constrained Two-Stage Hybrid-to-MiniLM Cross-Encoder Reranker - Score: 94.5/100**
   - *Problem*: BM25-only candidate pools create a first-stage recall ceiling, while pairwise DuoT5 models incur quadratic latency ($O(K^2)$) unsuitable for campus portals.
   - *Proposed Novelty*: Union candidate pooling (top-15 BM25 + top-15 Dense) followed by a distilled 6-layer MiniLM cross-encoder reranking the 30 candidates in under 35ms.
4. **Student Colloquial Generative Pseudo-Labeling (SC-GPL) - Score: 92.5/100**
   - *Problem*: Existing unsupervised domain adaptation methods generate pristine, formal queries from administrative text, failing to replicate informal, slang-infused student query distributions.
   - *Proposed Novelty*: Prompt-steered LLM personas ('stressed freshman', 'international student') generating realistic student variations for contrastive fine-tuning under zero human labels.
5. **Metadata-Augmented Dynamic Intent Prefixing (MAD-IP) - Score: 92.0/100**
   - *Problem*: Static instruction prefixes in E5/BGE fail to disambiguate terse 1-3 word student queries (e.g., 'refund', 'probation'), triggering semantic drift toward generic definitions.
   - *Proposed Novelty*: Lightweight intent classification prepending administrative context tags before embedding generation without modifying underlying transformer weights.

---

## 4. Key Artifacts and File Links

- **Final Publication PDF**: [Top_5_Research_Gaps_and_Novelty.pdf](file:///c:/Users/hkuma/Downloads/NLP%20Project/Final_Report/Top_5_Research_Gaps_and_Novelty.pdf)
- **BibTeX References File**: [References.bib](file:///c:/Users/hkuma/Downloads/NLP%20Project/Final_Report/References.bib)
- **Quantitative Comparison Matrix**: [Research_Gap_Matrix.xlsx](file:///c:/Users/hkuma/Downloads/NLP%20Project/Comparative_Analysis/Research_Gap_Matrix.xlsx)
- **Detailed Synthesis Document**: [Research_Paper_Comparison.md](file:///c:/Users/hkuma/Downloads/NLP%20Project/Comparative_Analysis/Research_Paper_Comparison.md)
- **Individual Analysis Folder**: [Individual_Analysis](file:///c:/Users/hkuma/Downloads/NLP%20Project/Individual_Analysis/)
- **Research Papers Archive**: [Research_Papers](file:///c:/Users/hkuma/Downloads/NLP%20Project/Research_Papers/)

---
*All files verified and delivered in accordance with academic systematic review standards.*
