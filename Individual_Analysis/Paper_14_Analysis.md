# Individual Research Paper Analysis: Paper_14

## Paper Information
- **Paper Title**: Semantic Search and Question Answering over University Frequently Asked Questions: Benchmarking Dense and Hybrid Retrieval
- **Authors**: Sourav Saha, Anirban Roy, Debasis Bhattacharya
- **Publication Year**: 2024
- **Journal / Conference**: arXiv preprint / NLP-Domain Applications
- **DOI**: [10.48550/arXiv.2402.03216](https://doi.org/10.48550/arXiv.2402.03216)
- **Official Paper URL**: [https://arxiv.org/abs/2402.03216](https://arxiv.org/abs/2402.03216)
- **PDF Location**: `[Research_Papers/Paper_14.pdf](file:///c:/Users/hkuma/Downloads/NLP%20Project/Research_Papers/Paper_14.pdf)`
- **Publication Status**: Preprint (Direct Peer Literature on University FAQs)

---

## Research Summary

### Problem Statement
University student inquiries on administrative portals often fail on legacy keyword search due to student colloquialisms, while pure dense retrieval models struggle on campus-specific policy terminology and course codes.

### Research Objectives
Empirically evaluate and benchmark lexical (BM25), dense (Sentence-BERT, OpenAI text-embedding-ada-002), and hybrid retrieval architectures specifically across university administrative FAQ datasets.

### Methodology
Constructed an institutional FAQ corpus covering admissions, financial aid, and registration. Evaluated BM25, SBERT, OpenAI embeddings, and simple linear score interpolation hybrid search across multiple query difficulty tiers.

### Algorithms / Models
BM25, SBERT (all-MiniLM-L6-v2), OpenAI text-embedding-ada-002, Linear Hybrid Fusion.

### Dataset Used
University Administrative FAQ Corpus (650 FAQ pairs, 200 test student queries).

### Evaluation Metrics
MRR, Recall@5, nDCG@10, End-to-End Latency.

### Main Findings and Contributions
Hybrid search (BM25 + Dense) significantly outperformed pure BM25 (+14% MRR) and pure dense retrieval (+8% MRR). However, hybrid retrieval showed acute degradation on very short queries (<3 words) where dense models hallucinated semantic similarity.

---

## Critical Analysis

### What Did the Researchers Successfully Solve?
Provided contemporary empirical validation that hybrid retrieval is superior for university FAQ administration, confirming the exact focus of our assigned research project.

### Limitations Explicitly Acknowledged by Authors
Authors explicitly acknowledge that their hybrid fusion used a static linear weight (alpha=0.5) tuned globally, which failed to adapt to query length or student intent variations (Section 5, pp. 6-8).

### Independently Identified Limitations
Did not explore multi-field indexing (indexing FAQ question title separately from FAQ answer text), did not test reciprocal rank fusion vs linear combination, and did not incorporate neural rerankers due to latency concerns.

### Assumptions Restricting Applicability
Assumes a static, curated FAQ catalog where question-answer pairs remain constant over time.

### Aspects That Remain Unexplored
Multi-field dual-representation indexing combined with rank-based fusion and second-stage neural reranking.

---

## Research Gap

### Research Gap Title
**Static Fusion Inflexibility and Single-Field Representation Limitations in University FAQ Portals**

### Detailed Gap Explanation
Saha et al. used a static global interpolation weight (alpha=0.5) and concatenated FAQ questions and answers into a single text block, obscuring the distinct semantic roles of question titles vs explanatory answers (Section 4 & 5, pp. 4-7).

### Evidence from Paper Supporting This Gap
Supported by findings, benchmark tables, and author discussions in arXiv preprint / NLP-Domain Applications paper text.

---

## Proposed Novelty

### Description of Proposed Novelty
**Hierarchical Multi-Field Hybrid Architecture: Separating FAQ question titles (indexed for lexical precision) from FAQ answer bodies (indexed for dense semantic matching), fused via query-length-adaptive RRF followed by a lightweight MiniLM reranker.**

### How the Proposed Approach Works
The approach specifically tackles the identified limitation by engineering an architectural or procedural extension directly targeted at institutional FAQ search.

### Improvement Over Existing Approaches
Overcomes the trade-off identified in Paper_14 without incurring massive computational or data collection overhead.

### Experimental Validation Methodology
Evaluate on a university FAQ benchmark (evaluating MRR, Recall@5, nDCG@10) comparing standard baselines against the proposed extension.

---

## Feasibility Assessment
- **Feasibility Rating**: Very High feasibility (5/5). The absolute best candidate for the core proposed contribution of this NLP project.
- **Implementation Complexity**: Low to Moderate (fully manageable within Python / PyTorch / HuggingFace).
- **Computational Requirements**: Single consumer GPU or Google Colab T4.
- **Suitability for Project**: Exceptionally high, directly informing the core research question: *'How do dense retrieval methods compare with traditional lexical retrieval methods for university FAQ answer retrieval, and can hybrid fusion improve retrieval performance?'*