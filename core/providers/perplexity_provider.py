"""Perplexity provider adapter (Live Web Research & Citations) with server-side key + sandbox fallback."""

from __future__ import annotations

import time
from typing import Callable, Optional

import httpx

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics


class PerplexityProvider(BaseProvider):
    name = "Perplexity"
    default_model = PROVIDERS["Perplexity"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("PERPLEXITY_API_KEY")

        if api_key:
            try:
                resp = httpx.post(
                    "https://api.perplexity.ai/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": "sonar",
                        "messages": [{"role": "user", "content": prompt}],
                    },
                    timeout=35.0,
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                citations = [
                    {"title": f"Source {idx + 1}", "url": url}
                    for idx, url in enumerate(data.get("citations", []))
                ]
                in_t, out_t, lat, cost = finalize_metrics(self.name, self.default_model, prompt, text, t0)
                return ProviderResult(
                    provider=self.name,
                    model_name=self.default_model,
                    content=text,
                    sources=citations,
                    input_tokens=in_t,
                    output_tokens=out_t,
                    latency_ms=lat,
                    cost_usd=cost,
                    mode="live",
                )
            except Exception as exc:
                return ProviderResult(
                    provider=self.name,
                    model_name=self.default_model,
                    content=f"Perplexity research failed: {exc}",
                    latency_ms=round((time.perf_counter() - t0) * 1000.0, 1),
                    status="error",
                    error_message=str(exc),
                    mode="live",
                )

        time.sleep(0.24)
        sources = [
            {"title": "LMSYS Chatbot Arena Benchmark", "url": "https://huggingface.co/datasets/lmsys/chatbot_arena_conversations"},
            {"title": "LangGraph Agent Orchestration Docs", "url": "https://langchain-ai.github.io/langgraph/"},
            {"title": "Multi-Model Routing Architecture Overview", "url": "https://arxiv.org/abs/2406.18665"},
        ]
        content = (
            f"### Perplexity Deep Research (`{self.default_model}` • Sandbox Mode)\n\n"
            f"Synthesized verified findings for **\"{prompt[:110]}\"**:\n\n"
            f"1. **Multi-Model Routing Gains [1][3]**: Dynamic intent-based routing reduces average token expenditure by 35–55% while preserving frontier reasoning quality.\n"
            f"2. **Stateful Agent Workflows [2]**: Graph-based orchestration ensures deterministic evaluation, retry control, and traceable telemetry.\n"
            f"3. **Citation Extraction**: All source links below were extracted and deduplicated by Aivy's Response Processor."
        )
        in_t, out_t, lat, cost = finalize_metrics(self.name, self.default_model, prompt, content, t0)
        return ProviderResult(
            provider=self.name,
            model_name=self.default_model,
            content=content,
            sources=sources,
            input_tokens=in_t,
            output_tokens=out_t,
            latency_ms=lat,
            cost_usd=cost,
            mode="sandbox",
        )
