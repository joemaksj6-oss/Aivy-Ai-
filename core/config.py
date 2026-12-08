"""Aivy server-side configuration, secret loading, and provider pricing/metadata."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"
HISTORICAL_CSV_PATH = DATA_DIR / "historical_baseline.csv"
SAMPLE_NEW_CSV_PATH = DATA_DIR / "sample_new_traffic.csv"


def _load_env_file(env_path: Path) -> None:
    """Load key=value pairs from .env without requiring python-dotenv."""
    try:
        from dotenv import load_dotenv  # type: ignore

        load_dotenv(dotenv_path=env_path, override=False)
        return
    except ImportError:
        pass

    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_env_file(BASE_DIR / ".env")


def get_secret(name: str, default: str = "") -> str:
    """Read a secret strictly on the server from env vars or Streamlit secrets."""
    val = os.getenv(name)
    if val:
        return val
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return default


def get_database_url() -> str:
    """Return configured database URL (defaults to local SQLite)."""
    default_db = f"sqlite:///{(DATA_DIR / 'aivy.db').as_posix()}"
    return get_secret("DATABASE_URL", default_db)


def ensure_directories() -> None:
    """Ensure required data and storage subdirectories exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("uploads", "images", "videos", "audio"):
        (STORAGE_DIR / sub).mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class ProviderSpec:
    name: str
    default_model: str
    category: str
    input_cost_per_1k: float
    output_cost_per_1k: float
    flat_media_cost: float
    env_key: str
    specialty: str


PROVIDERS: Dict[str, ProviderSpec] = {
    "OpenAI": ProviderSpec(
        name="OpenAI",
        default_model="gpt-4o-mini",
        category="TEXT",
        input_cost_per_1k=0.00015,
        output_cost_per_1k=0.00060,
        flat_media_cost=0.04,
        env_key="OPENAI_API_KEY",
        specialty="General AI & Image Gen",
    ),
    "Claude": ProviderSpec(
        name="Claude",
        default_model="claude-3-5-sonnet",
        category="TEXT",
        input_cost_per_1k=0.00300,
        output_cost_per_1k=0.01500,
        flat_media_cost=0.0,
        env_key="ANTHROPIC_API_KEY",
        specialty="Reasoning & Coding",
    ),
    "Gemini": ProviderSpec(
        name="Gemini",
        default_model="gemini-2.5-flash",
        category="TEXT",
        input_cost_per_1k=0.00010,
        output_cost_per_1k=0.00040,
        flat_media_cost=0.02,
        env_key="GEMINI_API_KEY",
        specialty="Multimodal & Fast Synthesis",
    ),
    "Perplexity": ProviderSpec(
        name="Perplexity",
        default_model="sonar-pro",
        category="RESEARCH",
        input_cost_per_1k=0.00100,
        output_cost_per_1k=0.00300,
        flat_media_cost=0.005,
        env_key="PERPLEXITY_API_KEY",
        specialty="Research & Live Web Search",
    ),
    "Runway": ProviderSpec(
        name="Runway",
        default_model="gen3a_turbo",
        category="VIDEO",
        input_cost_per_1k=0.0,
        output_cost_per_1k=0.0,
        flat_media_cost=0.25,
        env_key="RUNWAY_API_KEY",
        specialty="Video Gen & Image to Video",
    ),
    "ElevenLabs": ProviderSpec(
        name="ElevenLabs",
        default_model="eleven_multilingual_v2",
        category="AUDIO",
        input_cost_per_1k=0.00030,
        output_cost_per_1k=0.0,
        flat_media_cost=0.03,
        env_key="ELEVENLABS_API_KEY",
        specialty="Voice Gen & Text to Speech",
    ),
}


def provider_has_live_key(provider_name: str) -> bool:
    """Check whether a real API key is configured on the server."""
    spec = PROVIDERS.get(provider_name)
    if not spec:
        return False
    return bool(get_secret(spec.env_key, "").strip())


def estimate_cost(provider_name: str, input_tokens: int, output_tokens: int, is_media: bool = False) -> float:
    """Estimate USD cost for a provider execution."""
    spec = PROVIDERS.get(provider_name)
    if not spec:
        return 0.0
    token_cost = (input_tokens / 1000.0) * spec.input_cost_per_1k + (
        output_tokens / 1000.0
    ) * spec.output_cost_per_1k
    media_cost = spec.flat_media_cost if (is_media or spec.category in ("VIDEO", "AUDIO")) else 0.0
    return round(token_cost + media_cost, 6)
