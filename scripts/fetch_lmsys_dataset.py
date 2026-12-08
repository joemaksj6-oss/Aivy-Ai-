"""Generate or refresh Aivy's LMSYS Chatbot Arena-derived historical baseline & sample new traffic CSVs.

By default, generates a deterministic 500-row benchmark modeled on the public
`lmsys/chatbot_arena_conversations` schema (multi-model prompts, quality winner scores,
routing categories, latency, and cost), plus a 60-row `sample_new_traffic.csv`
representing new workload shifts for testing dynamic analytics updates.

Run with `--live-hf` (requires `datasets` library & network access) to pull live rows
from Hugging Face `lmsys/chatbot_arena_conversations` and normalize them into Aivy's schema.
"""

from __future__ import annotations

import argparse
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

PROMPT_POOL = {
    ("TEXT", "coding", "Claude", "claude-3-5-sonnet"): [
        "Refactor this Python asyncio worker pool to prevent memory leaks.",
        "Write a SQLAlchemy query with window functions for 7-day rolling retention.",
        "Debug a race condition in a LangGraph state reducer.",
        "Design a FastAPI SSE streaming endpoint with clean client disconnect handling.",
    ],
    ("TEXT", "reasoning", "Claude", "claude-3-5-sonnet"): [
        "Compare tradeoffs between SQLite WAL and PostgreSQL for multi-tenant analytics.",
        "Analyze failure modes in distributed LLM router fallback chains.",
        "Evaluate CAP theorem implications for an AI telemetry pipeline.",
    ],
    ("TEXT", "general_qa", "OpenAI", "gpt-4o-mini"): [
        "Draft a concise executive summary for an enterprise AI orchestration rollout.",
        "Explain retrieval-augmented generation to a product manager with concrete metrics.",
        "Create a structured onboarding checklist for machine learning engineers.",
    ],
    ("TEXT", "image_gen", "OpenAI", "dall-e-3"): [
        "Generate a futuristic dark-navy glassmorphism dashboard concept illustration.",
        "Create a minimalist glowing cyan neural core icon on deep navy.",
    ],
    ("TEXT", "multimodal", "Gemini", "gemini-2.5-flash"): [
        "Summarize key trends from the attached quarterly telemetry spreadsheet.",
        "Extract architectural components from the uploaded system diagram.",
        "Compare three product pricing tiers into a clean JSON schema.",
    ],
    ("RESEARCH", "web_research", "Perplexity", "sonar-pro"): [
        "What are the latest benchmarks comparing Claude 3.5, GPT-4o, and Gemini 2.5?",
        "Find recent academic papers on dynamic LLM routing and cost optimization.",
        "Summarize 2025 enterprise AI agent orchestration adoption statistics with citations.",
    ],
    ("VIDEO", "video_gen", "Runway", "gen3a_turbo"): [
        "Create a 5-second cinematic camera orbit around a glowing blue AI sphere.",
        "Generate an abstract neon cyan particle wave intro animation for Aivy.",
    ],
    ("AUDIO", "voice_tts", "ElevenLabs", "eleven_multilingual_v2"): [
        "Generate a calm futuristic voiceover introducing the Aivy platform.",
        "Convert this release summary into crisp spoken audio.",
    ],
}

COST_TABLE = {
    "OpenAI": (0.00015, 0.00060, 0.04),
    "Claude": (0.00300, 0.01500, 0.0),
    "Gemini": (0.00010, 0.00040, 0.0),
    "Perplexity": (0.00100, 0.00300, 0.005),
    "Runway": (0.0, 0.0, 0.25),
    "ElevenLabs": (0.00030, 0.0, 0.03),
}

LATENCY_BOUNDS = {
    "OpenAI": (420, 1450),
    "Claude": (580, 1900),
    "Gemini": (280, 980),
    "Perplexity": (850, 2400),
    "Runway": (3200, 7800),
    "ElevenLabs": (480, 1350),
}


def _build_rows(
    count: int,
    data_source: str,
    start_dt: datetime,
    seed: int,
    weights: list[float],
    failure_rate: float = 0.025,
    latency_multiplier: float = 1.0,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    keys = list(PROMPT_POOL.keys())
    rows: list[dict[str, Any]] = []

    for i in range(count):
        category, intent, provider, model = rng.choices(keys, weights=weights, k=1)[0]
        prompt = rng.choice(PROMPT_POOL[(category, intent, provider, model)])
        ts = start_dt + timedelta(hours=i * (720 / max(count, 1)))

        if category in ("VIDEO", "AUDIO"):
            in_tok = rng.randint(25, 95)
            out_tok = 0
        else:
            in_tok = rng.randint(80, 900)
            out_tok = rng.randint(140, 1400)
        tot_tok = in_tok + out_tok

        in_rate, out_rate, media_fee = COST_TABLE[provider]
        is_media = category in ("VIDEO", "AUDIO") or intent == "image_gen"
        cost = round((in_tok / 1000.0) * in_rate + (out_tok / 1000.0) * out_rate + (media_fee if is_media else 0.0), 6)

        lo, hi = LATENCY_BOUNDS[provider]
        latency = round(rng.uniform(lo, hi) * latency_multiplier, 1)

        is_err = rng.random() < failure_rate
        status = "error" if is_err else "success"
        err_msg = f"{provider} upstream timeout (> {int(latency)}ms)" if is_err else ""
        quality = round(rng.uniform(0.35, 0.58) if is_err else rng.uniform(0.81, 0.98), 3)

        rows.append(
            {
                "timestamp": ts.isoformat(),
                "data_source": data_source,
                "task_category": category,
                "intent_label": intent,
                "provider": provider,
                "model_name": model,
                "routing_mode": "auto" if rng.random() < 0.85 else "manual",
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "total_tokens": tot_tok,
                "cost_usd": cost,
                "latency_ms": latency,
                "status": status,
                "error_message": err_msg,
                "quality_score": quality,
                "prompt_preview": prompt[:140],
                "source_dataset_id": (
                    f"lmsys_arena_{10000 + i}" if data_source == "historical" else f"new_traffic_{2000 + i}"
                ),
            }
        )
    return rows


def generate_datasets() -> tuple[Path, Path]:
    """Write historical_baseline.csv (500 rows) and sample_new_traffic.csv (60 rows)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    hist_start = datetime(2026, 10, 1, tzinfo=timezone.utc)
    # Weights emphasize TEXT & RESEARCH like LMSYS Chatbot Arena while covering MEDIA
    hist_weights = [18, 14, 20, 8, 18, 12, 5, 5]
    hist_rows = _build_rows(
        count=500,
        data_source="historical",
        start_dt=hist_start,
        seed=42,
        weights=hist_weights,
        failure_rate=0.022,
        latency_multiplier=1.0,
    )
    hist_path = DATA_DIR / "historical_baseline.csv"
    pd.DataFrame(hist_rows).to_csv(hist_path, index=False)

    # New traffic shifts strongly toward Perplexity research + Runway video + slight latency rise
    new_start = datetime(2026, 11, 15, tzinfo=timezone.utc)
    new_weights = [12, 10, 10, 10, 12, 22, 16, 8]
    new_rows = _build_rows(
        count=60,
        data_source="uploaded",
        start_dt=new_start,
        seed=99,
        weights=new_weights,
        failure_rate=0.065,
        latency_multiplier=1.22,
    )
    new_path = DATA_DIR / "sample_new_traffic.csv"
    pd.DataFrame(new_rows).to_csv(new_path, index=False)
    return hist_path, new_path


def fetch_from_huggingface(limit: int = 500) -> Path:
    """Optionally pull live rows from Hugging Face `lmsys/chatbot_arena_conversations`."""
    from datasets import load_dataset  # type: ignore

    ds = load_dataset("lmsys/chatbot_arena_conversations", split="train", streaming=True)
    rows: list[dict[str, Any]] = []
    rng = random.Random(7)
    base_dt = datetime(2026, 10, 1, tzinfo=timezone.utc)

    def _map_provider(model_str: str) -> str:
        low = model_str.lower()
        if "claude" in low:
            return "Claude"
        if "gemini" in low or "palm" in low:
            return "Gemini"
        return "OpenAI"

    for idx, item in enumerate(ds):
        if idx >= limit:
            break
        winner = item.get("winner", "model_a")
        chosen_model = item.get("model_b") if winner == "model_b" else item.get("model_a", "gpt-4o-mini")
        provider = _map_provider(str(chosen_model))
        conv = item.get("conversation_a") or []
        prompt = conv[0].get("content", "Arena prompt") if conv else "Arena prompt"
        in_tok = max(40, len(prompt.split()) * 2)
        out_tok = rng.randint(150, 900)
        in_rate, out_rate, _ = COST_TABLE[provider]
        cost = round((in_tok / 1000.0) * in_rate + (out_tok / 1000.0) * out_rate, 6)
        lo, hi = LATENCY_BOUNDS[provider]
        rows.append(
            {
                "timestamp": (base_dt + timedelta(hours=idx)).isoformat(),
                "data_source": "historical",
                "task_category": "TEXT",
                "intent_label": "general_qa",
                "provider": provider,
                "model_name": str(chosen_model),
                "routing_mode": "auto",
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "total_tokens": in_tok + out_tok,
                "cost_usd": cost,
                "latency_ms": round(rng.uniform(lo, hi), 1),
                "status": "success",
                "error_message": "",
                "quality_score": round(rng.uniform(0.84, 0.97), 3),
                "prompt_preview": prompt.replace("\n", " ")[:140],
                "source_dataset_id": str(item.get("question_id", f"lmsys_{idx}")),
            }
        )

    out_path = DATA_DIR / "historical_baseline.csv"
    pd.DataFrame(rows).to_csv(out_path, index=False)
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-hf", action="store_true", help="Fetch live rows from HuggingFace LMSYS dataset")
    parser.add_argument("--limit", type=int, default=500)
    args = parser.parse_args()
    if args.live_hf:
        path = fetch_from_huggingface(limit=args.limit)
        print(f"Fetched LMSYS baseline to {path}")
    else:
        hist, new = generate_datasets()
        print(f"Generated {hist} and {new}")
