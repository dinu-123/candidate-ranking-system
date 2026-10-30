import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from features.honeypot   import detect_honeypot
from features.semantic   import cosine_similarity_matrix
from features.production import score as f2_score
from features.availability import score as f3_score
from features.notice     import score as f4_score
from features.skill_assess import score as f5_score
from features.trajectory import score as f6_score
from features.github     import score as f7_score
from features.logistics  import score as f8_score
from features.market     import score as f10_score
from features.education  import score as f_edu_bonus
from features.production import _only_services_career
from reasoning           import generate as make_reasoning
from keywords            import JD_TEXT_CROSS_ENCODER, LATERAL_KEYWORDS

                                                                                
WEIGHTS = {
    "F1": 0.25, "F2": 0.22, "F3": 0.15, "F5": 0.10,
    "F6": 0.08, "F4": 0.05, "F7": 0.05, "F8": 0.05, "F10": 0.05,
}
RE_RANK_POOL   = 500
CROSS_ENCODERS = [
    "cross-encoder/ms-marco-MiniLM-L-2-v2",                                     
    "cross-encoder/ms-marco-MiniLM-L-12-v2",                                    
]
RRF_FEATURES   = ["F1", "F2", "F3", "F5"]                                              
RRF_K          = 60                                                    

                                                                                
def parse_args():
    p = argparse.ArgumentParser(description="Phase B: Rank candidates from candidates.jsonl")
    p.add_argument("--candidates",  default="./candidates.jsonl")
    p.add_argument("--out",         default="./submission.csv")
    p.add_argument("--embeddings",  default="./embeddings.npy")
    p.add_argument("--stats",       default="./stats.json")
    p.add_argument("--skip-rerank", action="store_true",
                   help="Skip cross-encoder re-rank (useful for quick tests)")
    return p.parse_args()

                                                                                
def load_candidates(path: str) -> list:
    candidates = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                candidates.append(json.loads(line))
    return candidates

                                                                               
def build_profile_text(cand: dict) -> str:
    profile = cand.get("profile", {}) or {}
    skills  = cand.get("skills", []) or []
    career  = cand.get("career_history", []) or []

    headline = profile.get("headline") or ""
    summary  = (profile.get("summary") or "")[:300]
    skill_str = ", ".join(s.get("name", "") for s in skills[:15])
    roles_str = "; ".join(
        f"{r.get('title','')} at {r.get('company','')} "
        f"({r.get('duration_months', 0)}mo): {(r.get('description') or '')[:150]}"
        for r in career[:3]
    )
    return f"{headline}. {summary} Skills: {skill_str}. {roles_str}".strip()

                                                                               
def compute_features(candidates: list, embeddings: np.ndarray, stats: dict) -> pd.DataFrame:
    

       
    print(f"Computing features for {len(candidates):,} candidates...")
    t0 = time.time()

    jd_emb   = np.array(stats["jd_embedding"], dtype=np.float32)
    f1_all   = cosine_similarity_matrix(embeddings, jd_emb)              

    rows = []
    for i, cand in enumerate(candidates):
        is_hp = detect_honeypot(cand)

                                               
                                                                            
                                                                               
                                                                              
                                                             
        career = cand.get("career_history", []) or []
        is_all_services = _only_services_career(career)

        is_lateral = bool(career) and any(
            kw in (career[0].get("title") or "").lower()
            for kw in LATERAL_KEYWORDS
        )

        if is_hp or is_all_services or is_lateral:
            flag_reason = "honeypot" if is_hp else "all-services"
            row = {
                "candidate_id": cand["candidate_id"],
                "is_honeypot": True,                                       
                "F1": 0.0, "F2": 0.0, "F3": 0.0, "F4": 0.0, "F5": 0.0,
                "F6": 0.0, "F7": 0.0, "F8": 0.0, "F10": 0.0, "F_edu": 0.0,
                "base_score": 0.0, "final_score": 0.0,
                "_flag": flag_reason,
            }
        else:
            f1  = float(f1_all[i])
            f2  = f2_score(cand)
            f3  = f3_score(cand)
            f4  = f4_score(cand)
            f5  = f5_score(cand)
            f6  = f6_score(cand)
            f7  = f7_score(cand)
            f8  = f8_score(cand)
            f10 = f10_score(cand, stats)

                                                                    
            edu_b = f_edu_bonus(cand)

            base = (
                WEIGHTS["F1"]  * f1
                + WEIGHTS["F2"]  * f2
                + WEIGHTS["F3"]  * f3
                + WEIGHTS["F5"]  * f5
                + WEIGHTS["F6"]  * f6
                + WEIGHTS["F4"]  * f4
                + WEIGHTS["F7"]  * f7
                + WEIGHTS["F8"]  * f8
                + WEIGHTS["F10"] * f10
            )

                                                                              
                                                                              
                                                                   
            stuffer_gate = 1.0 - 0.15 * max(0.0, f1 - 0.7) * max(0.0, 0.4 - f2)

                                                                              
                                                                                
            avail_gate = 1.0 - 0.10 * max(0.0, f1 - 0.7) * max(0.0, 0.3 - f3)

                                                                 
            final = min(1.0, base * stuffer_gate * avail_gate + edu_b)

            row = {
                "candidate_id": cand["candidate_id"], "is_honeypot": False,
                "F1": f1, "F2": f2, "F3": f3, "F4": f4, "F5": f5,
                "F6": f6, "F7": f7, "F8": f8, "F10": f10, "F_edu": edu_b,
                "base_score": round(base, 7),
                "final_score": round(final, 7),
            }

        rows.append(row)
        if (i + 1) % 10_000 == 0:
            print(f"  {i+1:>7,} / {len(candidates):,}  ({time.time()-t0:.0f}s)")

    df = pd.DataFrame(rows)
    print(f"Feature computation done in {time.time()-t0:.1f}s")
    return df

                                                                            
def cross_encoder_rerank(
    candidates: list,
    pool_indices: list,
    model_names: list,
) -> list[tuple[int, float]]:
    

       
    try:
        from sentence_transformers.cross_encoder import CrossEncoder
    except ImportError:
        print("WARNING: sentence-transformers not installed. Skipping cross-encoder.")
        return [(idx, 0.0) for idx in pool_indices]

    TOP_FINE = 50                                           

                                                               
    all_pairs = [
        (JD_TEXT_CROSS_ENCODER, build_profile_text(candidates[idx]))
        for idx in pool_indices
    ]

                                                                              
    fast_name = model_names[0]
    print(f"  [Pass 1 — fast ] {fast_name}  ×{len(pool_indices)} pairs...")
    t0 = time.time()
    fast_ce  = CrossEncoder(fast_name)
    fast_raw = np.array(
        fast_ce.predict(all_pairs, show_progress_bar=False), dtype=np.float32
    )
    f_lo, f_hi    = fast_raw.min(), fast_raw.max()
    fast_normed   = (fast_raw - f_lo) / (f_hi - f_lo + 1e-9)
    fast_order    = np.argsort(-fast_raw)                                        
    print(f"    Done in {time.time()-t0:.1f}s")

                                        
    top50_pool_pos = fast_order[:TOP_FINE].tolist()
    top50_indices  = [pool_indices[p] for p in top50_pool_pos]
    top50_pairs    = [all_pairs[p]    for p in top50_pool_pos]

                                                                             
    fine_name = model_names[1]
    print(f"  [Pass 2 — fine  ] {fine_name}  ×{TOP_FINE} pairs...")
    t0 = time.time()
    fine_ce  = CrossEncoder(fine_name)
    fine_raw = np.array(
        fine_ce.predict(top50_pairs, show_progress_bar=False), dtype=np.float32
    )
    fn_lo, fn_hi = fine_raw.min(), fine_raw.max()
    fine_normed  = (fine_raw - fn_lo) / (fn_hi - fn_lo + 1e-9)
    fine_order   = np.argsort(-fine_raw)                                     
    print(f"    Done in {time.time()-t0:.1f}s")

                                                                               
    result = []

                                                               
    for j in fine_order:
        result.append((top50_indices[j], 0.50 + 0.50 * float(fine_normed[j])))

                                                                                   
    for p in fast_order[TOP_FINE:]:
        cand_idx = pool_indices[p]
        result.append((cand_idx, 0.50 * float(fast_normed[p])))

    return result

                                                                             
def compute_rrf_scores(
    df: pd.DataFrame, features: list, k: int = 60
) -> np.ndarray:
    

       
    rrf = np.zeros(len(df), dtype=np.float64)
    for feat in features:
        ranks = df[feat].rank(ascending=False, method="min").values
        rrf  += 1.0 / (k + ranks)
    return rrf

def stretch_top10k(df: pd.DataFrame, k: int = 10_000) -> pd.Series:
    

       
    top_scores = df["final_score"].nlargest(min(k, len(df)))
    lo, hi = float(top_scores.min()), float(top_scores.max())
    if hi > lo:
        stretched = ((df["final_score"] - lo) / (hi - lo)).clip(0.0, 1.0)
    else:
        stretched = pd.Series(np.ones(len(df)), index=df.index)
    return stretched

                                                                                
def main():
    args    = parse_args()
    t_total = time.time()

                             
    print(f"[Load] embeddings from {args.embeddings}...")
    embeddings = np.load(args.embeddings)
    print(f"       shape: {embeddings.shape}")

    print(f"[Load] stats from {args.stats}...")
    with open(args.stats, "r") as f:
        stats = json.load(f)

    print(f"[Load] candidates from {args.candidates}...")
    candidates = load_candidates(args.candidates)
    print(f"       {len(candidates):,} candidates loaded.")

    assert len(candidates) == embeddings.shape[0], (
        f"Mismatch: {len(candidates)} candidates vs {embeddings.shape[0]} embeddings"
    )

                         
    df = compute_features(candidates, embeddings, stats)

                                                                                
    print(f"\n[Sort] Selecting top-{RE_RANK_POOL} pool via RRF + min-max stretch...")

                                                
                                                                     
    rrf_scores = compute_rrf_scores(df, RRF_FEATURES, k=RRF_K)
    df["rrf_score"] = rrf_scores

                                                                                 
    df["stretched_score"] = stretch_top10k(df, k=10_000)

    df_sorted = (
        df.sort_values(
            ["rrf_score", "stretched_score"],
            ascending=[False, False],
        ).reset_index()                                                      
    )

    top_pool_positions = df_sorted["index"].iloc[:RE_RANK_POOL].tolist()
    top_rrf = df_sorted["rrf_score"].iloc[0]
    bot_rrf = df_sorted["rrf_score"].iloc[RE_RANK_POOL - 1]
    print(f"       RRF score range in pool: {bot_rrf:.6f} – {top_rrf:.6f}")

                                                                             
    if not args.skip_rerank:
        print(f"\n[Rerank] Two-pass cross-encoder on top-{RE_RANK_POOL}...")
        reranked = cross_encoder_rerank(candidates, top_pool_positions, CROSS_ENCODERS)
                                                                                          
                                                                                             

                                                                 
                                                                               
                                                                  
        final_with_ce = reranked[:100]
        final_indices = [idx for idx, _ in final_with_ce]

                                                                            
                                                                                   
        ce_score_map = {idx: ce for idx, ce in reranked}
        def submission_score(cand_idx: int) -> float:
            return round(0.30 + 0.70 * ce_score_map[cand_idx], 7)

    else:
        print("[Rerank] Skipped (--skip-rerank)")
                                                                           
                                                                       
        df_sorted_skip = (
            df.sort_values(
                ["final_score", "candidate_id"],
                ascending=[False, True]
            ).reset_index()
        )
        final_indices = df_sorted_skip["index"].iloc[:100].tolist()
                                                                               
        def submission_score(cand_idx: int) -> float:
            return round(float(df.iloc[cand_idx]["final_score"]), 7)

                                          
    assert len(final_indices) == 100 and len(set(final_indices)) == 100,        "Could not assemble 100 unique candidates — pool too small?"

                                                                               
    print("\n[Reasoning] Generating strings for 100 candidates...")
    output_rows = []
    for rank_pos, cand_idx in enumerate(final_indices, start=1):
        cand      = candidates[cand_idx]
        feat_row  = df.iloc[cand_idx].to_dict()
        reasoning = make_reasoning(cand, rank_pos, feat_row)
        output_rows.append({
            "candidate_id": cand["candidate_id"],
            "rank":         rank_pos,
            "score":        submission_score(cand_idx),
            "reasoning":    reasoning,
        })

                                                                                  
    result = pd.DataFrame(output_rows)

                               
                                                                                  
                                                                        
                                                                      
                                                                                

                                                                                 
    assert len(result) == 100,                               "Expected 100 rows"
    assert result["candidate_id"].nunique() == 100,          "Duplicate candidate IDs"
    assert result["score"].notna().all(),                    "Null scores found"
    assert result["rank"].tolist() == list(range(1, 101)),   "rank column malformed"
                                                                              
    assert all(
        result["score"].iloc[i] >= result["score"].iloc[i + 1]
        for i in range(99)
    ), "score column is not non-increasing by rank"
                                                             
    for i in range(99):
        s1 = result["score"].iloc[i]
        s2 = result["score"].iloc[i + 1]
        c1 = result["candidate_id"].iloc[i]
        c2 = result["candidate_id"].iloc[i + 1]
        assert not (s1 == s2 and c1 > c2),            f"Tiebreak violation at ranks {i+1}/{i+2}: {c1} > {c2} with equal scores"

                                                                                 
    result.to_csv(args.out, index=False)
    elapsed = time.time() - t_total
    print(f"\n[DONE] submission.csv written -> {args.out}")
    print(f"   Total Phase B runtime: {elapsed/60:.2f} min ({elapsed:.1f}s)")
    print(f"   Score range: {result['score'].min():.5f} to {result['score'].max():.5f}  "
          f"(spread: {result['score'].max()-result['score'].min():.5f})")
    print(f"\nTop-5:")
    print(result[["rank", "candidate_id", "score"]].head(5).to_string(index=False))

if __name__ == "__main__":
    main()
