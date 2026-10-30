import gradio as gr
import json
import io
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

SPACE_LIMIT = 500

def run_ranker(jsonl_file, skip_rerank: bool):
    if jsonl_file is None:
        return None, "Please upload a candidates.jsonl file."

    try:
        candidates = []
        with open(jsonl_file.name, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        candidates.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue

        if not candidates:
            return None, "No valid JSON lines found in the uploaded file."

        truncated = ""
        if len(candidates) > SPACE_LIMIT:
            truncated = f"  ⚠️ Truncated to {SPACE_LIMIT} records (uploaded {len(candidates):,})"
            candidates = candidates[:SPACE_LIMIT]

        stats_path = Path("stats.json")
        if not stats_path.exists():
            return None, "stats.json not found. Please ensure it is present in the Space files."

        with open(stats_path) as f:
            stats = json.load(f)

        from sentence_transformers import SentenceTransformer
        from precompute import build_candidate_text
        from rank import compute_features, cross_encoder_rerank, CROSS_ENCODERS, build_profile_text
        from reasoning import generate as make_reasoning

        model = SentenceTransformer("BAAI/bge-small-en-v1.5")
        texts = [build_candidate_text(c) for c in candidates]
        embeddings = model.encode(
            texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
        ).astype(np.float32)

        df = compute_features(candidates, embeddings, stats)

        n_pool = min(len(candidates), 100)
        df_sorted = df.sort_values("final_score", ascending=False).reset_index()
        pool = df_sorted["index"].iloc[:n_pool].tolist()

        if not skip_rerank and len(pool) >= 10:
            reranked = cross_encoder_rerank(candidates, pool, CROSS_ENCODERS)
            top_indices = [idx for idx, _ in reranked[:10]]
            ce_map = {idx: ce for idx, ce in reranked}
            def sub_score(idx):
                return round(0.30 + 0.70 * ce_map[idx], 4)
        else:
            top_indices = pool[:10]
            def sub_score(idx):
                return round(float(df.iloc[idx]["final_score"]), 4)

        output_rows = []
        for rank_pos, idx in enumerate(top_indices, start=1):
            cand = candidates[idx]
            feat = df.iloc[idx].to_dict()
            profile = cand.get("profile", {}) or {}
            output_rows.append({
                "Rank":         rank_pos,
                "ID":           cand["candidate_id"],
                "Score":        sub_score(idx),
                "Title":        profile.get("current_title", ""),
                "Company":      profile.get("current_company", ""),
                "YoE":          profile.get("years_of_experience", ""),
                "F1(sem)":      round(feat.get("F1", 0), 3),
                "F2(prod)":     round(feat.get("F2", 0), 3),
                "F3(avail)":    round(feat.get("F3", 0), 3),
                "Reasoning":    make_reasoning(cand, rank_pos, feat),
            })

        result_df = pd.DataFrame(output_rows)
        honeypots = int(df["is_honeypot"].sum())
        status = (
            f"✅ Ranked {len(candidates)} candidates in this batch.  "
            f"Honeypots/disqualified: {honeypots}.  "
            f"Showing top-{len(output_rows)}.{truncated}"
        )
        return result_df, status

    except Exception as e:
        import traceback
        return None, f"❌ Error: {e}\n\n{traceback.format_exc()}"


with gr.Blocks(title="Redrob AI Ranker", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 🤖 Redrob Hackathon — Senior AI Engineer Ranker
        Upload a `candidates.jsonl` file (≤ 500 records) to rank candidates against the Senior AI Engineer JD.
        Uses the full Phase B pipeline: bi-encoder semantic match + 9 feature scores + honeypot detection + optional cross-encoder re-rank.
        """
    )

    with gr.Row():
        with gr.Column(scale=1):
            file_input = gr.File(
                label="Upload candidates.jsonl",
                file_types=[".jsonl", ".json"],
            )
            skip_cb = gr.Checkbox(
                label="Skip cross-encoder re-rank (faster, uses composite score only)",
                value=True,
            )
            run_btn = gr.Button("🚀 Run Ranker", variant="primary")

        with gr.Column(scale=3):
            status_out = gr.Textbox(label="Status", interactive=False)
            table_out  = gr.Dataframe(
                label="Top-10 Ranked Candidates",
                interactive=False,
                wrap=True,
            )

    with gr.Accordion("ℹ️ Pipeline Details", open=False):
        gr.Markdown(
            """
            **Features** (weighted composite):
            | Code | Feature | Weight |
            |------|---------|--------|
            | F1 | Bi-encoder cosine similarity (BAAI/bge-small-en-v1.5) | 0.25 |
            | F2 | Production ML depth (title tier + AI keyword density) | 0.22 |
            | F3 | Availability (response rate, open-to-work, last active) | 0.15 |
            | F5 | JD-matched skill assessments | 0.10 |
            | F6 | Career trajectory + NLP/IR specialisation | 0.08 |
            | F4/F7/F8/F10 | Notice period, GitHub, logistics, market fit | 0.05 each |

            **Hard disqualifiers (score forced to 0):**
            - F9 Honeypot: 9 structural integrity rules (fictional employers, impossible dates, Junior+senior-YoE mismatch, etc.)
            - All-services career: 100% IT consulting with no product company experience
            - Lateral domain: CV / robotics / speech primary focus

            **Re-rank (optional):** Two-pass cross-encoder ensemble — MiniLM-L-2-v2 (fast, 500→50) then MiniLM-L-12-v2 (fine, 50→10).
            """
        )

    run_btn.click(
        fn=run_ranker,
        inputs=[file_input, skip_cb],
        outputs=[table_out, status_out],
    )

demo.launch()
