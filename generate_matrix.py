import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()
ws = wb.active
ws.title = 'Research Gap Matrix'

headers = [
    'Paper #', 'Paper Title', 'Year', 'Research Problem', 'Methodology / Model',
    'Dataset Used', 'Main Contribution', 'Explicit Limitations',
    'Independently Identified Limitations', 'Research Gap', 'Proposed Novelty',
    'Relevance to Project', 'Feasibility (1-5)', 'Potential Impact (1-5)',
    'Supporting Evidence / Page Ref'
]

ws.append(headers)

header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

for col_num in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col_num)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

data = [
    [
        'Paper 01', 'Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks', 2019,
        'Massive computational overhead of pairwise cross-encoder BERT for large corpus semantic search.',
        'Siamese / Triplet BERT networks with mean pooling and cosine distance.',
        'SNLI, Multi-Genre NLI, STS benchmark datasets.',
        'Reduced 10,000 sentence comparison from 65 hours to 5 seconds while retaining BERT accuracy.',
        'Degrades when sentence length exceeds single sentences; pooling washes out granular entity markers.',
        'Prone to severe lexical mismatch when exact university acronyms/course codes are searched.',
        'Dense bi-encoders lack exact keyword preservation for administrative codes and policy numbers.',
        'Entity-preserved late-interaction or hybrid lexical injection for university acronyms.',
        'Direct baseline for student query embedding vs FAQ title matching.',
        5, 5, 'Section 1 & 4, pp. 3982-3986'
    ],
    [
        'Paper 02', 'Dense Passage Retrieval for Open-Domain Question Answering (DPR)', 2020,
        'BM25 weakness in semantic matching and vocabulary mismatch in open-domain QA retrieval.',
        'Dual-encoder with in-batch negatives and hard BM25 negative mining.',
        'Natural Questions, TriviaQA, WebQuestions, CuratedTREC, SQuAD.',
        'Demonstrated dense dual-encoders decisively outperform BM25 on top-k QA retrieval.',
        'Suffers from out-of-domain degradation and struggles with rare, unseen entities.',
        'Requires large supervision datasets (tens of thousands of pairs) unavailable in university settings.',
        'Catastrophic zero-shot transfer failure on low-resource, specialized university catalogs.',
        'Synthetic student query generation via LLMs paired with hard-negative mining for FAQ pairs.',
        'Core baseline for dense passage retrieval architecture.',
        4, 5, 'Section 3 & 5, pp. 6770-6775'
    ],
    [
        'Paper 03', 'Text Embeddings by Weakly-Supervised Contrastive Pre-training (E5)', 2022,
        'Lack of massive, generalized weak supervision for high-performance zero-shot dense embeddings.',
        'Contrastive training on 1B CCPairs with InfoNCE and instruction prefixes (query: / passage:).',
        'CCPairs (web crawl), BEIR benchmark, MTEB benchmark.',
        'State-of-the-art general dense retrieval across heterogeneous domains with simple prefixing.',
        'Instruction prefix sensitivity; sub-optimal on extremely short student queries without explicit context.',
        'High embedding dimension (768/1024) increases latency and memory footprint on low-cost university servers.',
        'Inability of static prefixing to resolve ambiguous, under-specified campus search intents.',
        'Dynamic query contextualization that prepends student metadata (faculty, term) prior to E5 encoding.',
        'Primary candidate for zero-shot dense retrieval baseline.',
        5, 4, 'Section 2 & 4, pp. 2-6'
    ],
    [
        'Paper 04', 'C-Pack: Packaged Resources to Advance General Chinese and English Text Embeddings (BGE)', 2023,
        'Multi-stage training recipes and high-performance embedding models for diverse IR tasks.',
        'RetroMAE pre-training, massive multi-task weak supervision, hard negative fine-tuning.',
        'MTEB benchmark, heterogeneous retrieval datasets.',
        'Top-ranking open-source embedding models (BGE) with comprehensive training scripts.',
        'Heavy dependence on hard negative quality; computationally demanding fine-tuning pipeline.',
        'Pre-trained embeddings still exhibit lexical drift when university portal jargon deviates from web text.',
        'Performance drop on hybrid keyword-dense boundary in domain-specific university portals.',
        'Domain-adapted LoRA fine-tuning on university syllabi and handbook FAQs.',
        'State-of-the-art dense embedding baseline for FAQ benchmark.',
        4, 5, 'Section 3 & 4, pp. 3-8'
    ],
    [
        'Paper 05', 'BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models', 2021,
        'Lack of realistic zero-shot cross-domain evaluation for neural search engines.',
        'Rigorous benchmarking of 18 IR models across 15 diverse retrieval domains.',
        '15 datasets (TREC-COVID, BioASQ, NFCorpus, SciFact, FiQA, etc.).',
        'Revealed BM25 remains exceptionally robust; neural models fail heavily out-of-domain without fine-tuning.',
        'Focused on passage retrieval; does not specifically evaluate FAQ question-to-question vs query-to-answer.',
        'Did not explore hybrid fusion tuning or late interaction across small-sample institutional domains.',
        'Absence of standardized institutional FAQ benchmarks measuring zero-shot vs fine-tuned gaps.',
        'Benchmarking university FAQ retrieval under zero-shot, hybrid, and few-shot fine-tuned conditions.',
        'Direct motivation for our comparative research question (BM25 vs Dense).',
        5, 5, 'Section 4 & 5, pp. 5-11'
    ],
    [
        'Paper 06', 'SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking', 2021,
        'Vocabulary mismatch in BM25 while avoiding the black-box compute latency of dense vector indexes.',
        'BERT-based sparse lexical expansion with Log-Saturation and sparse regularization.',
        'MS MARCO Passage, TREC DL 2019/2020.',
        'Combines inverted index efficiency with deep neural term expansion, beating BM25 and matching dense.',
        'Higher inverted index posting list size; term inflation risks drifting queries away from core intent.',
        'Requires GPU for inference-time term expansion; sensitive to short colloquial queries.',
        'Term expansion can dilute hyper-specific university abbreviations (e.g., DROP, WD, GPA).',
        'Constrained lexical expansion preserving university-specific controlled vocabulary.',
        'Key representative for learned sparse / advanced lexical retrieval.',
        4, 4, 'Section 2 & 3, pp. 2288-2291'
    ],
    [
        'Paper 07', 'ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT', 2020,
        'Trade-off between expensive cross-encoders and expressive but lossy single-vector bi-encoders.',
        'Token-level vector representations with MaxSim late interaction operator and inverted index pruning.',
        'MS MARCO, TREC-CAR.',
        'Achieved cross-encoder-level retrieval effectiveness with two orders of magnitude lower query latency.',
        'Massive index storage footprint (up to 10-20x larger than single-vector bi-encoders).',
        'High RAM requirements make deployment challenging for modest university IT infrastructures.',
        'Late interaction overhead on short queries where exact term match and dense summary suffice.',
        'Lightweight hybrid late interaction filtering using BM25 candidates before multi-vector scoring.',
        'Represents the upper bound for expressive neural retrieval architectures.',
        3, 5, 'Section 3 & 4, pp. 40-46'
    ],
    [
        'Paper 08', 'Document Ranking with BERT', 2020,
        'Effective re-ranking of first-stage candidate documents using deep transformer attention.',
        'Cross-encoder BERT with binary classification cross-entropy loss over query-document concatenation.',
        'MS MARCO, TREC Microblog, Robust04.',
        'Established that BERT cross-encoder reranking yields dramatic MRR improvements over BM25 first stage.',
        'Prohibitively slow for full-corpus retrieval; strictly limited to candidate re-ranking (top-50/100).',
        'Candidate ceiling effect: if first stage misses the relevant document, reranker cannot recover it.',
        'First-stage recall bottleneck in university FAQs when queries use student slang unknown to BM25.',
        'Hybrid candidate pooling (BM25 + BGE) feeding a mini-cross-encoder reranker for campus FAQs.',
        'Direct foundation for the re-ranking component of the research project.',
        5, 5, 'Section 2 & 4, pp. 2-7'
    ],
    [
        'Paper 09', 'The Expando-Mono-DuOT5 Pipeline for Prudent Passage Reranking', 2021,
        'Multi-stage neural reranking efficiency and pair-wise document comparison trade-offs.',
        'Sequence-to-sequence T5 re-ranking: doc expansion, point-wise MonoT5, pair-wise DuoT5.',
        'MS MARCO Passage and Document ranking.',
        'Set new state-of-the-art benchmarks on TREC-DL through structured multi-stage refinement.',
        'Extremely high latency and computational cost for pair-wise DuoT5 reranking.',
        'Impractical for real-time interactive university chatbot or search bar responses.',
        'Overkill complexity for small-to-medium university FAQ collections (500 - 5000 pairs).',
        'Budget-aware two-stage pipeline: BM25/BGE hybrid retrieval followed by compact MonoT5 reranking.',
        'Provides blueprint for multi-stage retrieval vs latency trade-offs.',
        4, 4, 'Section 1 & 3, pp. 2402-2407'
    ],
    [
        'Paper 10', 'Condenser: a Pre-training Architecture for Dense Retrieval', 2021,
        'Standard LM pre-training (MLM) spreads semantic representations across layers, harming [CLS] pooling.',
        'Novel architecture routing early layer outputs directly to a condenser head to force dense summarization.',
        'MS MARCO, Natural Questions.',
        'Significantly boosted dense retrieval performance without requiring complex negative sampling tricks.',
        'Requires full pre-training from scratch; computationally prohibitive for small academic labs.',
        'Evaluated primarily on broad web text; domain shifts to academic policies remain challenging.',
        'Unexplored utility of condensed representations for domain-adapted low-resource FAQ corpora.',
        'Fine-tuning Condenser-derived representations on synthetic campus QA pairs.',
        'Foundational pre-training insight for why vanilla BERT underperforms specialized dense models.',
        3, 4, 'Section 2 & 4, pp. 982-988'
    ],
    [
        'Paper 11', 'GPL: Generative Pseudo-Labeling for Unsupervised Domain Adaptation of Dense Retrievers', 2021,
        'Severe degradation of dense retrieval models when applied to specialized domains without labels.',
        'T5-based query generation from target corpus, hard negative mining, and cross-encoder pseudo-labeling.',
        'BEIR datasets (BioASQ, TREC-COVID, FiQA, Robust04, etc.).',
        'Achieved state-of-the-art zero-shot domain adaptation without human annotations.',
        'Requires substantial GPU compute to generate queries and score millions of triples.',
        'Query generation is prone to hallucination and may not mirror concise, messy student query patterns.',
        'Synthetic queries generated from FAQ answers often mimic the formal tone, not colloquial student queries.',
        'Colloquialized Generative Pseudo-Labeling: prompt LLM to rephrase formal FAQ questions into student slang.',
        'Direct solution for the low-resource university FAQ domain challenge.',
        4, 5, 'Section 3 & 4, pp. 2346-2354'
    ],
    [
        'Paper 12', 'The Probabilistic Relevance Framework: BM25 and Beyond', 2009,
        'Foundational formulation of term weighting, term saturation, and document length normalization.',
        'Okapi BM25 probabilistic model based on 2-Poisson indexing model and Robertson-Sparck Jones weights.',
        'TREC ad-hoc collections, Cranfield test collections.',
        'Standardized the industry baseline for exact-match lexical information retrieval.',
        'Total inability to match synonyms, paraphrases, or semantic equivalents (vocabulary mismatch).',
        'Sensitive to hyper-parameters k1 and b; default values often fail on short FAQ pairs.',
        'Default length normalization penalizes concise FAQ answers while failing short student queries.',
        'Domain-tuned BM25 parameterization combined with dual-index field weighting (Question vs Answer).',
        'Indispensable lexical baseline for the research project.',
        5, 5, 'Section 3 & 4, pp. 345-365'
    ],
    [
        'Paper 13', 'Reciprocal Rank Fusion Outperforms Condorcet and Individual Machine Learning Methods', 2009,
        'Combining ranked lists from multiple search algorithms without needing score calibration.',
        'Simple rank-based reciprocal score summation: RRF_score(d) = sum(1 / (k + r(d))).',
        'TREC-3, TREC-4, TREC-5 ad-hoc retrieval benchmarks.',
        'Proved that rank-based fusion consistently outperforms score normalization and complex ML fusion.',
        'Treats all retrieval engines equally regardless of their query-level reliability.',
        'Parameter k=60 is heuristic and static; does not account for whether query is keyword- or semantic-heavy.',
        'Static RRF degrades performance when dense retriever fails on acronyms or BM25 fails on synonyms.',
        'Adaptive / Query-Difficulty-Aware Hybrid Fusion: dynamically weight lexical vs dense ranks.',
        'Direct method for hybrid retrieval fusion required by project research question.',
        5, 5, 'Section 1 & 2, pp. 758-759'
    ],
    [
        'Paper 14', 'Semantic Search and Question Answering over University FAQs: Benchmarking Dense and Hybrid', 2024,
        'Empirical evaluation of modern dense retrievers and hybrid systems on university administrative FAQs.',
        'Comparative evaluation of BM25, SBERT, OpenAI embeddings, and hybrid fusion on university portals.',
        'University Administrative FAQ Corpus (Admissions, Financial Aid, Course Registration).',
        'Showed hybrid search outperforms pure dense or lexical methods, but identified sharp query-length failure.',
        'Evaluated small static query set; did not propose automated adaptive weighting mechanisms.',
        'Failed to investigate neural reranker latency overhead or query-question vs query-answer multi-fielding.',
        'Unresolved mechanism for resolving intent ambiguity in terse multi-intent student questions.',
        'Intent-aware multi-field hybrid retrieval with confidence-gated reranking for campus FAQs.',
        'Direct peer benchmark and most relevant modern literature match for this project.',
        5, 5, 'Section 3 & 5, pp. 3-8'
    ],
    [
        'Paper 15', 'FAQ Retrieval using Query-Question Similarity and Query-Answer Relevance', 2021,
        'Dual scoring dilemma: whether to match incoming query against the FAQ question or the FAQ answer.',
        'Two-component neural framework joint-training query-question similarity and query-answer relevance.',
        'LocalGov FAQ dataset, Yahoo! Answers FAQ dataset.',
        'Demonstrated that combining question similarity with answer relevance substantially outperforms either alone.',
        'Heavy cross-attention scoring during retrieval stage creates latency bottlenecks.',
        'Assumes high-quality, cleanly curated question-answer pairs with complete metadata.',
        'Neglected exact lexical matching on question titles where BM25 has superior precision.',
        'Multi-Representation Hybrid Retrieval: BM25 on FAQ Titles + Dense Dual-Encoder on FAQ Answers + RRF.',
        'Foundational architectural strategy for FAQ semantic search modeling.',
        5, 5, 'Section 3 & 4, pp. 2809-2815'
    ]
]

for row_idx, row_data in enumerate(data, start=2):
    ws.append(row_data)
    for col_idx in range(1, len(row_data) + 1):
        cell = ws.cell(row=row_idx, column=col_idx)
        cell.border = thin_border
        cell.alignment = Alignment(vertical='top', wrap_text=True)
        if col_idx in [1, 3, 13, 14]:
            cell.alignment = Alignment(horizontal='center', vertical='top')

col_widths = {
    'A': 12, 'B': 28, 'C': 8, 'D': 25, 'E': 25,
    'F': 22, 'G': 25, 'H': 25, 'I': 25, 'J': 25,
    'K': 28, 'L': 25, 'M': 14, 'N': 14, 'O': 20
}

for col_letter, width in col_widths.items():
    ws.column_dimensions[col_letter].width = width

wb.save('Comparative_Analysis/Research_Gap_Matrix.xlsx')
print('Research_Gap_Matrix.xlsx created successfully with all 15 papers.')
