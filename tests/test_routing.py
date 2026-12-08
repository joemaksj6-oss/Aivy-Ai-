"""Tests for Aivy LangGraph Intent Classifier, Model Router, and full pipeline execution."""

from __future__ import annotations

import os
from pathlib import Path

from core.orchestrator.graph import run_pipeline_stream
from core.orchestrator.intent_classifier import classify_intent
from core.orchestrator.model_router import route_model


def test_intent_classification_branches():
    assert classify_intent("Write a Python FastAPI endpoint")[0] == "TEXT"
    assert classify_intent("Research latest LLM benchmarks with citations")[0] == "RESEARCH"
    assert classify_intent("Generate a cinematic video of a glowing core")[0] == "VIDEO"
    assert classify_intent("Narrate this intro as spoken audio")[0] == "AUDIO"


def test_auto_model_router_picks_expected_providers():
    assert route_model("TEXT", "coding", "Auto", "balanced")[0] == "Claude"
    assert route_model("TEXT", "general_qa", "Auto", "lowest_cost")[0] == "Gemini"
    assert route_model("RESEARCH", "web_research", "Auto", "balanced")[0] == "Perplexity"
    assert route_model("VIDEO", "video_gen", "Auto", "balanced")[0] == "Runway"
    assert route_model("AUDIO", "voice_tts", "Auto", "balanced")[0] == "ElevenLabs"
    assert route_model("TEXT", "coding", "OpenAI", "balanced")[0] == "OpenAI"


def test_full_langgraph_pipeline_stream(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'test_pipe.db').as_posix()}")
    from core.db.seed import seed_database

    seed_database()
    updates = list(
        run_pipeline_stream(
            prompt="Research latest multi-model routing papers with sources",
            user_id=1,
            session_id="test-sess",
            selected_model="Auto",
        )
    )
    assert len(updates) >= 5
    final_state = updates[-1]["state"]
    assert final_state["chosen_provider"] == "Perplexity"
    assert final_state["normalized_response"]["quality_score"] > 0.7
    assert len(final_state["normalized_response"]["sources"]) >= 1
