import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

from keywords import JD_TEXT_EMBEDDING

def parse_args():
    p = argparse.ArgumentParser(description="Phase A: Embed all candidates and compute pool stats")
    p.add_argument("--candidates",  default="./candidates.jsonl", help="Path to candidates.jsonl")
    p.add_argument("--out-dir",     default="./",                 help="Output directory for embeddings.npy and stats.json")
    p.add_argument("--model",       default="BAAI/bge-small-en-v1.5", help="Sentence-transformers model name")
    p.add_argument("--batch-size",  type=int, default=512,        help="Embedding batch size")
    return p.parse_args()

def build_candidate_text(cand: dict) -> str:
    

       
    profile = cand.get("profile", {}) or {}
    skills  = cand.get("skills", []) or []
    career  = cand.get("career_history", []) or []

    headline    = profile.get("headline") or ""
    skill_names = " ".join(s.get("name", "") for s in skills[:20])
    recent      = career[:2]
    role_titles = " ".join(r.get("title", "") or "" for r in recent)
    role_descs  = " ".join((r.get("description") or "")[:200] for r in recent)

    return f"{headline} {skill_names} {role_titles} {role_descs}".strip()

def compute_stats(candidates: list) -> dict:
    

       
    print(f"Computing pool-level stats over {len(candidates):,} candidates...")

    stat_fields = [
        "saved_by_recruiters_30d",
        "profile_views_received_30d",
        "endorsements_received",
        "connection_count",
        "github_activity_score",
        "profile_completeness_score",
        "recruiter_response_rate",
        "interview_completion_rate",
        "offer_acceptance_rate",
    ]

    raw: dict = {f: [] for f in stat_fields}

    for cand in candidates:
        signals = cand.get("redrob_signals", {}) or {}
        for field in stat_fields:
            v = signals.get(field)
            if v is not None and v != -1:
                raw[field].append(float(v))

    stats = {}
    for field, vals in raw.items():
        if vals:
            arr = sorted(vals)
            stats[f"{field}_sorted"] = arr
            stats[f"{field}_min"]    = float(arr[0])
            stats[f"{field}_max"]    = float(arr[-1])
            stats[f"{field}_mean"]   = float(sum(arr) / len(arr))

    print(f"  Stats computed for {len(stat_fields)} fields.")
    return stats

def embed_all(candidates: list, model_name: str, batch_size: int) -> np.ndarray:
                                                                                        
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("ERROR: sentence-transformers not installed.")
        print("  Run: pip install sentence-transformers")
        sys.exit(1)

    print(f"Loading model: {model_name}")
    model = SentenceTransformer(model_name)

    print(f"Building candidate texts...")
    texts = [build_candidate_text(c) for c in candidates]

    print(f"Embedding {len(texts):,} candidates (batch_size={batch_size})...")
    t0 = time.time()
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,                                                          
    )
    elapsed = time.time() - t0
    print(f"Embedding complete: {elapsed / 60:.1f} min | shape: {embeddings.shape}")
    return embeddings.astype(np.float32)

def embed_jd(model_name: str) -> np.ndarray:
                                                        
    from sentence_transformers import SentenceTransformer
    print("Embedding JD text...")
    model = SentenceTransformer(model_name)
    jd_emb = model.encode(
        [JD_TEXT_EMBEDDING],
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return jd_emb[0].astype(np.float32)

def main():
    args    = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    t_start = time.time()

                             
    print(f"\n[Step 1] Loading candidates from {args.candidates}...")
    candidates = []
    with open(args.candidates, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                candidates.append(json.loads(line))
    print(f"  Loaded {len(candidates):,} candidates.")

                              
    print("\n[Step 2] Computing pool-level stats...")
    stats = compute_stats(candidates)

                      
    print("\n[Step 3] Embedding JD...")
    jd_emb = embed_jd(args.model)
    stats["jd_embedding"] = jd_emb.tolist()

                     
    stats_path = out_dir / "stats.json"
    with open(stats_path, "w") as f:
        json.dump(stats, f)
    print(f"  stats.json saved → {stats_path}")

                                  
    print("\n[Step 4] Embedding all candidates...")
    embeddings = embed_all(candidates, args.model, args.batch_size)

                         
    emb_path = out_dir / "embeddings.npy"
    np.save(emb_path, embeddings)
    size_mb = emb_path.stat().st_size / 1e6
    print(f"  embeddings.npy saved → {emb_path}  ({size_mb:.1f} MB)")

    total = time.time() - t_start
    print(f"\nPhase A complete in {total / 60:.1f} min.")

if __name__ == "__main__":
    main()
