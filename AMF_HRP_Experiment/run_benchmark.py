"""
AMF-HRP & Supervised ML Meta-Ranker Benchmarking Script
Implements and evaluates:
  B1: BM25 (concatenated title + answer)
  B2: Dense SBERT MiniLM (all-MiniLM-L6-v2)
  B3: Dense E5-base (intfloat/e5-base-v2)
  B4: Dense BGE-base (BAAI/bge-base-en-v1.5)
  B5: Static RRF (BM25 + BGE-base, k=60)
  B6: BM25 + MiniLM Cross-Encoder Reranker
  B7: AMF-HRP (Decoupled Title BM25 + Body BGE + Gated RRF + MiniLM Reranker)
  B7-ML: AMF-HRP-ML (Supervised LogisticRegression Meta-Ranker trained on dev split)
Plus Component Ablations & Paired Randomization Significance Tests (Holm-Bonferroni).
"""

import json
import math
import os
import re
import time
import random
import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# -------------------------------------------------------------------------
# Tokenization & Query Analyzer g(q)
# -------------------------------------------------------------------------
TOKEN_RE = re.compile(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*")
ENTITY_RE = re.compile(
    r"\b(?:[A-Z]{2,5}[-]?\d{2,4}[A-Z]?|1098-T|W-2|I-20|FAFSA|F-1|Form\s+[A-Z0-9-]+)\b"
)
INTERROGATIVE_CUES = {
    "how", "what", "when", "where", "why", "who", "which",
    "can", "could", "do", "does", "did", "is", "are", "am", "will", "would", "should"
}


def tokenize(text: str):
    return [t.lower() for t in TOKEN_RE.findall(text)]


def extract_entities(text: str):
    return [m.group(0).lower() for m in ENTITY_RE.finditer(text)]


def classify_query(q: str):
    """Rule-based query analyzer g(q) from Section V.D."""
    if ENTITY_RE.search(q):
        return "entity"
    toks = tokenize(q)
    if len(toks) >= 4 and (toks[0] in INTERROGATIVE_CUES or any(t in INTERROGATIVE_CUES for t in toks[:3]) or "?" in q):
        return "natural"
    if len(toks) <= 3:
        return "short"
    return "natural"


# -------------------------------------------------------------------------
# Evaluation Metrics
# -------------------------------------------------------------------------
def compute_metrics(ranked_ids_list, gold_ids, latencies_ms):
    mrr_list = []
    r5_list = []
    r30_list = []
    ndcg10_list = []

    for ranked, gold in zip(ranked_ids_list, gold_ids):
        if gold in ranked:
            rank = ranked.index(gold) + 1
            mrr_list.append(1.0 / rank)
            r5_list.append(1.0 if rank <= 5 else 0.0)
            r30_list.append(1.0 if rank <= 30 else 0.0)
            ndcg10_list.append(1.0 / math.log2(rank + 1) if rank <= 10 else 0.0)
        else:
            mrr_list.append(0.0)
            r5_list.append(0.0)
            r30_list.append(0.0)
            ndcg10_list.append(0.0)

    lat_arr = np.array(latencies_ms, dtype=float)
    return {
        "MRR": float(np.mean(mrr_list)),
        "R@5": float(np.mean(r5_list)),
        "R@30": float(np.mean(r30_list)),
        "nDCG@10": float(np.mean(ndcg10_list)),
        "lat_mean": float(np.mean(lat_arr)),
        "lat_p95": float(np.percentile(lat_arr, 95)),
        "per_query_mrr": mrr_list,
        "per_query_ndcg10": ndcg10_list,
    }


def paired_randomization_test(scores_a, scores_b, n_iters=5000):
    """Two-sided paired randomization test for mean difference (scores_a - scores_b)."""
    diff = np.array(scores_a) - np.array(scores_b)
    obs = abs(np.mean(diff))
    if obs == 0:
        return 1.0
    count = 0
    for _ in range(n_iters):
        signs = np.random.choice([-1.0, 1.0], size=len(diff))
        if abs(np.mean(diff * signs)) >= obs:
            count += 1
    return (count + 1) / (n_iters + 1)


# -------------------------------------------------------------------------
# Main Benchmark Pipeline
# -------------------------------------------------------------------------
def main():
    os.makedirs("results", exist_ok=True)
    with open("data/university_faqs.json", "r", encoding="utf-8") as f:
        faqs = json.load(f)
    with open("data/queries_dev.json", "r", encoding="utf-8") as f:
        dev_queries = json.load(f)
    with open("data/queries_test.json", "r", encoding="utf-8") as f:
        test_queries = json.load(f)

    faq_ids = [x["id"] for x in faqs]
    id_to_idx = {fid: i for i, fid in enumerate(faq_ids)}
    titles = [x["title"] for x in faqs]
    bodies = [x["answer"] for x in faqs]
    concats = [f"{x['title']} {x['answer']}" for x in faqs]

    print(f"Loaded {len(faqs)} FAQs | {len(dev_queries)} dev | {len(test_queries)} test queries.")

    # 1. Load Open-Source Neural Models
    print("Loading SentenceTransformer & CrossEncoder models...")
    t0 = time.time()
    sbert_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    e5_model = SentenceTransformer("intfloat/e5-base-v2")
    bge_model = SentenceTransformer("BAAI/bge-base-en-v1.5")
    ce_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", max_length=256)
    print(f"Models loaded in {time.time() - t0:.2f}s.")

    # 2. Offline Corpus Indexing
    print("Building offline BM25 and FAISS dense indexes...")
    tokenized_concats = [tokenize(c) for c in concats]
    tokenized_titles = [tokenize(t) for t in titles]

    def build_faiss_ip(model, texts):
        emb = model.encode(texts, normalize_embeddings=True, batch_size=64, show_progress_bar=False)
        emb = np.asarray(emb, dtype="float32")
        index = faiss.IndexFlatIP(emb.shape[1])
        index.add(emb)
        return index, emb

    idx_sbert_concat, _ = build_faiss_ip(sbert_model, concats)
    idx_e5_concat, _ = build_faiss_ip(e5_model, [f"passage: {c}" for c in concats])
    idx_bge_concat, _ = build_faiss_ip(bge_model, concats)
    idx_bge_body, _ = build_faiss_ip(bge_model, bodies)

    # Pre-encode query vectors for warm-up & fast ablation
    # Note: During latency timing we call model.encode([q]) online per query!
    # Warm up CPU caches
    _ = sbert_model.encode(["warm up query"], normalize_embeddings=True, show_progress_bar=False)
    _ = e5_model.encode(["query: warm up query"], normalize_embeddings=True, show_progress_bar=False)
    _ = bge_model.encode(["Represent this sentence for searching relevant passages: warm up query"], normalize_embeddings=True, show_progress_bar=False)
    _ = ce_model.predict([("warm up", "warm up document")], show_progress_bar=False)

    # 3. Hyperparameter Tuning on Dev Split (30%)
    print("Tuning BM25 (k1, b) and Gated RRF parameters on dev split...")
    dev_gold = [q["gold_id"] for q in dev_queries]

    best_bm25_concat_cfg = (1.2, 0.75)
    best_bm25_concat_mrr = -1.0
    for k1 in [0.5, 0.9, 1.2, 1.5]:
        for b in [0.2, 0.4, 0.6, 0.75]:
            bm25_tmp = BM25Okapi(tokenized_concats, k1=k1, b=b)
            ranked = []
            for q in dev_queries:
                scores = bm25_tmp.get_scores(tokenize(q["query"]))
                top_idx = np.argsort(-scores)[:30]
                ranked.append([faq_ids[i] for i in top_idx])
            m = compute_metrics(ranked, dev_gold, [1.0]*len(dev_gold))["MRR"]
            if m > best_bm25_concat_mrr:
                best_bm25_concat_mrr = m
                best_bm25_concat_cfg = (k1, b)

    best_bm25_title_cfg = (0.9, 0.4)
    best_bm25_title_mrr = -1.0
    for k1 in [0.5, 0.9, 1.2, 1.5]:
        for b in [0.2, 0.4, 0.6, 0.75]:
            bm25_tmp = BM25Okapi(tokenized_titles, k1=k1, b=b)
            ranked = []
            for q in dev_queries:
                scores = bm25_tmp.get_scores(tokenize(q["query"]))
                top_idx = np.argsort(-scores)[:30]
                ranked.append([faq_ids[i] for i in top_idx])
            m = compute_metrics(ranked, dev_gold, [1.0]*len(dev_gold))["MRR"]
            if m > best_bm25_title_mrr:
                best_bm25_title_mrr = m
                best_bm25_title_cfg = (k1, b)

    print(f"Best BM25 (concat): k1={best_bm25_concat_cfg[0]}, b={best_bm25_concat_cfg[1]} (dev MRR={best_bm25_concat_mrr:.4f})")
    print(f"Best BM25 (title):  k1={best_bm25_title_cfg[0]}, b={best_bm25_title_cfg[1]} (dev MRR={best_bm25_title_mrr:.4f})")

    bm25_concat = BM25Okapi(tokenized_concats, k1=best_bm25_concat_cfg[0], b=best_bm25_concat_cfg[1])
    bm25_title = BM25Okapi(tokenized_titles, k1=best_bm25_title_cfg[0], b=best_bm25_title_cfg[1])

    # Tune Gated RRF on dev split
    BGE_INSTR = "Represent this sentence for searching relevant passages: "
    best_gate_cfg = (10, 0.85, 0.80)
    best_gate_mrr = -1.0

    # Precompute dev rankings for fast grid search
    dev_lex_ranks = []
    dev_den_ranks = []
    for q in dev_queries:
        s_lex = bm25_title.get_scores(tokenize(q["query"]))
        lex_top = np.argsort(-s_lex)[:20]
        q_emb = bge_model.encode([BGE_INSTR + q["query"]], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_body.search(q_emb, 20)
        dev_lex_ranks.append(list(lex_top))
        dev_den_ranks.append(list(den_top[0]))

    for rrf_k in [10, 30, 60]:
        for l_ent in [0.7, 0.8, 0.85, 0.9]:
            for l_nat in [0.7, 0.8, 0.9]:
                ranked = []
                for q, l_list, d_list in zip(dev_queries, dev_lex_ranks, dev_den_ranks):
                    qtype = classify_query(q["query"])
                    if qtype == "entity":
                        wl, wd = l_ent, 1.0 - l_ent
                    elif qtype == "natural":
                        wl, wd = 1.0 - l_nat, l_nat
                    else:
                        wl, wd = 0.5, 0.5
                    scores = {}
                    for r, idx in enumerate(l_list[:15], start=1):
                        scores[idx] = scores.get(idx, 0.0) + wl / (rrf_k + r)
                    for r, idx in enumerate(d_list[:15], start=1):
                        scores[idx] = scores.get(idx, 0.0) + wd / (rrf_k + r)
                    sorted_idx = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
                    ranked.append([faq_ids[i] for i in sorted_idx])
                m = compute_metrics(ranked, dev_gold, [1.0]*len(dev_gold))["MRR"]
                if m > best_gate_mrr:
                    best_gate_mrr = m
                    best_gate_cfg = (rrf_k, l_ent, l_nat)

    rrf_k_opt, l_ent_opt, l_nat_opt = best_gate_cfg
    print(f"Best Gated RRF: k={rrf_k_opt}, lambda_lex(ent)={l_ent_opt}, lambda_den(nat)={l_nat_opt} (dev MRR={best_gate_mrr:.4f})")

    # -------------------------------------------------------------------------
    # 4. Train Supervised ML Meta-Ranker (B7-ML) on 30% Dev Split
    # -------------------------------------------------------------------------
    print("Training Supervised ML Meta-Ranker (LogisticRegression) on dev split...")

    def build_candidate_features(q_text, cand_indices, bm25_t_scores, bm25_c_scores, bge_b_scores, bge_c_scores, gated_scores, ce_scores):
        qtype = classify_query(q_text)
        is_ent = 1.0 if qtype == "entity" else 0.0
        is_short = 1.0 if qtype == "short" else 0.0
        is_nat = 1.0 if qtype == "natural" else 0.0
        q_entities = set(extract_entities(q_text))

        def norm_arr(arr):
            mn, mx = np.min(arr), np.max(arr)
            if mx - mn < 1e-9:
                return np.zeros_like(arr)
            return (arr - mn) / (mx - mn)

        b_t_n = norm_arr(np.array([bm25_t_scores[i] for i in cand_indices], dtype=float))
        b_c_n = norm_arr(np.array([bm25_c_scores[i] for i in cand_indices], dtype=float))
        d_b_n = np.array([bge_b_scores[i] for i in cand_indices], dtype=float)
        d_c_n = np.array([bge_c_scores[i] for i in cand_indices], dtype=float)
        g_n = norm_arr(np.array([gated_scores.get(i, 0.0) for i in cand_indices], dtype=float))
        ce_n = norm_arr(np.array(ce_scores, dtype=float))

        feats = []
        for pos, idx in enumerate(cand_indices):
            title_lower = titles[idx].lower()
            ent_hit = 1.0 if (q_entities and any(e in title_lower for e in q_entities)) else 0.0
            f = [
                b_t_n[pos],
                b_c_n[pos],
                d_b_n[pos],
                d_c_n[pos],
                g_n[pos],
                ce_n[pos],
                ent_hit,
                b_t_n[pos] * is_ent,
                d_b_n[pos] * is_nat,
                ce_n[pos] * is_nat,
                ent_hit * is_ent,
                ce_n[pos] * is_short,
            ]
            feats.append(f)
        return np.array(feats, dtype=float)

    X_train_list, y_train_list = [], []
    for q in dev_queries:
        qt = q["query"]
        gold_idx = id_to_idx[q["gold_id"]]
        s_lex_t = bm25_title.get_scores(tokenize(qt))
        s_lex_c = bm25_concat.get_scores(tokenize(qt))
        q_emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        sims_b, top_b = idx_bge_body.search(q_emb, len(faqs))
        bge_b_scores = np.zeros(len(faqs))
        for sc, ix in zip(sims_b[0], top_b[0]):
            bge_b_scores[ix] = sc
        sims_c, top_c = idx_bge_concat.search(q_emb, len(faqs))
        bge_c_scores = np.zeros(len(faqs))
        for sc, ix in zip(sims_c[0], top_c[0]):
            bge_c_scores[ix] = sc

        lex_top = list(np.argsort(-s_lex_t)[:15])
        den_top = list(top_b[0][:15])
        qtype = classify_query(qt)
        wl, wd = (l_ent_opt, 1.0 - l_ent_opt) if qtype == "entity" else ((1.0 - l_nat_opt, l_nat_opt) if qtype == "natural" else (0.5, 0.5))
        g_scores = {}
        for r, ix in enumerate(lex_top, 1):
            g_scores[ix] = g_scores.get(ix, 0.0) + wl / (rrf_k_opt + r)
        for r, ix in enumerate(den_top, 1):
            g_scores[ix] = g_scores.get(ix, 0.0) + wd / (rrf_k_opt + r)

        pool = sorted(g_scores.keys(), key=lambda x: g_scores[x], reverse=True)[:30]
        if gold_idx not in pool:
            pool[-1] = gold_idx
        pairs = [(qt, concats[ix]) for ix in pool]
        ce_scores = ce_model.predict(pairs, show_progress_bar=False)
        feats = build_candidate_features(qt, pool, s_lex_t, s_lex_c, bge_b_scores, bge_c_scores, g_scores, ce_scores)
        labels = [1 if ix == gold_idx else 0 for ix in pool]
        X_train_list.append(feats)
        y_train_list.extend(labels)

    X_train = np.vstack(X_train_list)
    y_train = np.array(y_train_list)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    meta_clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000, random_state=SEED)
    meta_clf.fit(X_train_scaled, y_train)
    print(f"Meta-ranker trained on {len(y_train)} dev candidate pairs (positives={int(y_train.sum())}).")

    # -------------------------------------------------------------------------
    # 5. Evaluate All Systems (B1-B7 + B7-ML + Ablations) on Held-Out Test Split
    # -------------------------------------------------------------------------
    print("Evaluating all systems on held-out test split (168 queries)...")
    test_gold = [q["gold_id"] for q in test_queries]
    test_strata = [q["stratum"] for q in test_queries]

    results = {}

    def eval_system(name, runner_fn):
        ranked_all = []
        lat_all = []
        for q in test_queries:
            t_start = time.perf_counter()
            ranked_ids = runner_fn(q["query"])
            t_end = time.perf_counter()
            ranked_all.append(ranked_ids)
            lat_all.append((t_end - t_start) * 1000.0)
        overall = compute_metrics(ranked_all, test_gold, lat_all)
        by_stratum = {}
        for st in ["entity", "short", "natural"]:
            idxs = [i for i, s in enumerate(test_strata) if s == st]
            by_stratum[st] = compute_metrics(
                [ranked_all[i] for i in idxs],
                [test_gold[i] for i in idxs],
                [lat_all[i] for i in idxs],
            )
        results[name] = {"overall": overall, "strata": by_stratum}
        print(f"  {name:24s} | MRR={overall['MRR']:.4f} | R@5={overall['R@5']:.4f} | nDCG@10={overall['nDCG@10']:.4f} | Lat={overall['lat_mean']:.2f}ms (p95={overall['lat_p95']:.2f}ms)")

    # B1: BM25 (concat)
    def run_b1(qt):
        sc = bm25_concat.get_scores(tokenize(qt))
        return [faq_ids[i] for i in np.argsort(-sc)[:30]]

    # B2: SBERT MiniLM
    def run_b2(qt):
        emb = sbert_model.encode([qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, ix = idx_sbert_concat.search(emb, 30)
        return [faq_ids[i] for i in ix[0]]

    # B3: E5-base
    def run_b3(qt):
        emb = e5_model.encode([f"query: {qt}"], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, ix = idx_e5_concat.search(emb, 30)
        return [faq_ids[i] for i in ix[0]]

    # B4: BGE-base
    def run_b4(qt):
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, ix = idx_bge_concat.search(emb, 30)
        return [faq_ids[i] for i in ix[0]]

    # B5: Static RRF (BM25 concat + BGE concat, k=60)
    def run_b5(qt):
        sc = bm25_concat.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_concat.search(emb, 15)
        scores = {}
        for r, i in enumerate(lex_top, 1):
            scores[i] = scores.get(i, 0.0) + 1.0 / (60 + r)
        for r, i in enumerate(den_top[0], 1):
            scores[i] = scores.get(i, 0.0) + 1.0 / (60 + r)
        return [faq_ids[i] for i in sorted(scores.keys(), key=lambda x: scores[x], reverse=True)]

    # B6: BM25 + MiniLM Cross-Encoder
    def run_b6(qt):
        sc = bm25_concat.get_scores(tokenize(qt))
        pool = list(np.argsort(-sc)[:30])
        ce_scores = ce_model.predict([(qt, concats[i]) for i in pool], show_progress_bar=False)
        order = np.argsort(-ce_scores)
        return [faq_ids[pool[o]] for o in order]

    # B7: AMF-HRP (Proposed)
    def run_b7(qt):
        qtype = classify_query(qt)
        wl, wd = (l_ent_opt, 1.0 - l_ent_opt) if qtype == "entity" else ((1.0 - l_nat_opt, l_nat_opt) if qtype == "natural" else (0.5, 0.5))
        sc_lex = bm25_title.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc_lex)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_body.search(emb, 15)
        scores = {}
        for r, i in enumerate(lex_top, 1):
            scores[i] = scores.get(i, 0.0) + wl / (rrf_k_opt + r)
        for r, i in enumerate(den_top[0], 1):
            scores[i] = scores.get(i, 0.0) + wd / (rrf_k_opt + r)
        pool = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:30]
        ce_scores = ce_model.predict([(qt, concats[i]) for i in pool], show_progress_bar=False)
        order = np.argsort(-ce_scores)
        return [faq_ids[pool[o]] for o in order]

    # B7-ML: AMF-HRP + Supervised ML Meta-Ranker
    def run_b7_ml(qt):
        qtype = classify_query(qt)
        wl, wd = (l_ent_opt, 1.0 - l_ent_opt) if qtype == "entity" else ((1.0 - l_nat_opt, l_nat_opt) if qtype == "natural" else (0.5, 0.5))
        sc_lex_t = bm25_title.get_scores(tokenize(qt))
        sc_lex_c = bm25_concat.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc_lex_t)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        sims_b, den_top_b = idx_bge_body.search(emb, len(faqs))
        bge_b_scores = np.zeros(len(faqs))
        for sc, ix in zip(sims_b[0], den_top_b[0]):
            bge_b_scores[ix] = sc
        sims_c, den_top_c = idx_bge_concat.search(emb, len(faqs))
        bge_c_scores = np.zeros(len(faqs))
        for sc, ix in zip(sims_c[0], den_top_c[0]):
            bge_c_scores[ix] = sc
        g_scores = {}
        for r, i in enumerate(lex_top, 1):
            g_scores[i] = g_scores.get(i, 0.0) + wl / (rrf_k_opt + r)
        for r, i in enumerate(den_top_b[0][:15], 1):
            g_scores[i] = g_scores.get(i, 0.0) + wd / (rrf_k_opt + r)
        pool = sorted(g_scores.keys(), key=lambda x: g_scores[x], reverse=True)[:30]
        ce_scores = ce_model.predict([(qt, concats[i]) for i in pool], show_progress_bar=False)
        feats = build_candidate_features(qt, pool, sc_lex_t, sc_lex_c, bge_b_scores, bge_c_scores, g_scores, ce_scores)
        probs = meta_clf.predict_proba(scaler.transform(feats))[:, 1]
        order = np.argsort(-probs)
        return [faq_ids[pool[o]] for o in order]

    # Ablations of B7
    def run_abl_concat(qt):
        qtype = classify_query(qt)
        wl, wd = (l_ent_opt, 1.0 - l_ent_opt) if qtype == "entity" else ((1.0 - l_nat_opt, l_nat_opt) if qtype == "natural" else (0.5, 0.5))
        sc_lex = bm25_concat.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc_lex)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_concat.search(emb, 15)
        scores = {}
        for r, i in enumerate(lex_top, 1):
            scores[i] = scores.get(i, 0.0) + wl / (rrf_k_opt + r)
        for r, i in enumerate(den_top[0], 1):
            scores[i] = scores.get(i, 0.0) + wd / (rrf_k_opt + r)
        pool = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:30]
        ce_scores = ce_model.predict([(qt, concats[i]) for i in pool], show_progress_bar=False)
        return [faq_ids[pool[o]] for o in np.argsort(-ce_scores)]

    def run_abl_static(qt):
        sc_lex = bm25_title.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc_lex)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_body.search(emb, 15)
        scores = {}
        for r, i in enumerate(lex_top, 1):
            scores[i] = scores.get(i, 0.0) + 0.5 / (rrf_k_opt + r)
        for r, i in enumerate(den_top[0], 1):
            scores[i] = scores.get(i, 0.0) + 0.5 / (rrf_k_opt + r)
        pool = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:30]
        ce_scores = ce_model.predict([(qt, concats[i]) for i in pool], show_progress_bar=False)
        return [faq_ids[pool[o]] for o in np.argsort(-ce_scores)]

    def run_abl_no_rerank(qt):
        qtype = classify_query(qt)
        wl, wd = (l_ent_opt, 1.0 - l_ent_opt) if qtype == "entity" else ((1.0 - l_nat_opt, l_nat_opt) if qtype == "natural" else (0.5, 0.5))
        sc_lex = bm25_title.get_scores(tokenize(qt))
        lex_top = np.argsort(-sc_lex)[:15]
        emb = bge_model.encode([BGE_INSTR + qt], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        _, den_top = idx_bge_body.search(emb, 15)
        scores = {}
        for r, i in enumerate(lex_top, 1):
            scores[i] = scores.get(i, 0.0) + wl / (rrf_k_opt + r)
        for r, i in enumerate(den_top[0], 1):
            scores[i] = scores.get(i, 0.0) + wd / (rrf_k_opt + r)
        return [faq_ids[i] for i in sorted(scores.keys(), key=lambda x: scores[x], reverse=True)[:30]]

    eval_system("B1 BM25 (concat.)", run_b1)
    eval_system("B2 SBERT MiniLM", run_b2)
    eval_system("B3 E5-base", run_b3)
    eval_system("B4 BGE-base", run_b4)
    eval_system("B5 Static RRF", run_b5)
    eval_system("B6 BM25+MiniLM", run_b6)
    eval_system("B7 AMF-HRP (proposed)", run_b7)
    eval_system("B7-ML AMF-HRP+Meta", run_b7_ml)
    eval_system("Abl1 -Decoupled", run_abl_concat)
    eval_system("Abl2 -Gated", run_abl_static)
    eval_system("Abl3 -Reranker", run_abl_no_rerank)

    # 6. Paired Randomization Significance Tests (Holm-Bonferroni)
    print("\nPaired Randomization Tests (B7-ML vs B1..B6 on MRR):")
    target_mrr = results["B7-ML AMF-HRP+Meta"]["overall"]["per_query_mrr"]
    baselines = ["B1 BM25 (concat.)", "B2 SBERT MiniLM", "B3 E5-base", "B4 BGE-base", "B5 Static RRF", "B6 BM25+MiniLM"]
    pvals = []
    for bname in baselines:
        p = paired_randomization_test(target_mrr, results[bname]["overall"]["per_query_mrr"])
        pvals.append((bname, p))
    pvals.sort(key=lambda x: x[1])
    m_tests = len(pvals)
    sig_results = {}
    for rank_i, (bname, p) in enumerate(pvals):
        holm_thresh = 0.05 / (m_tests - rank_i)
        sig = p < holm_thresh
        sig_results[bname] = {"raw_p": p, "holm_threshold": holm_thresh, "significant_0.05": sig}
        print(f"  vs {bname:20s}: p={p:.4f} (Holm thresh={holm_thresh:.4f}, sig={sig})")

    # Strip per-query lists before saving clean JSON summary
    clean_results = {}
    for sys_name, sys_data in results.items():
        clean_results[sys_name] = {
            "overall": {k: v for k, v in sys_data["overall"].items() if not k.startswith("per_query")},
            "strata": {
                st: {k: v for k, v in st_data.items() if not k.startswith("per_query")}
                for st, st_data in sys_data["strata"].items()
            },
        }

    output_payload = {
        "dev_tuning": {
            "bm25_concat_k1": best_bm25_concat_cfg[0],
            "bm25_concat_b": best_bm25_concat_cfg[1],
            "bm25_title_k1": best_bm25_title_cfg[0],
            "bm25_title_b": best_bm25_title_cfg[1],
            "rrf_k": rrf_k_opt,
            "lambda_lex_entity": l_ent_opt,
            "lambda_den_natural": l_nat_opt,
        },
        "systems": clean_results,
        "significance_b7_ml_vs_baselines": sig_results,
    }

    with open("results/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(output_payload, f, indent=2)

    print("\nSaved results/benchmark_results.json successfully.")


if __name__ == "__main__":
    main()
