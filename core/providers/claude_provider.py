"""Claude provider adapter (Reasoning & Coding) with server-side key + sandbox fallback."""

from __future__ import annotations

import time
from typing import Callable, Optional

import httpx

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics


class ClaudeProvider(BaseProvider):
    name = "Claude"
    default_model = PROVIDERS["Claude"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("ANTHROPIC_API_KEY")

        if api_key:
            try:
                resp = httpx.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": "claude-3-5-sonnet-latest",
                        "max_tokens": 1024,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                    timeout=30.0,
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["content"][0]["text"]
                usage = data.get("usage", {})
                in_t = int(usage.get("input_tokens", 100))
                out_t = int(usage.get("output_tokens", 220))
                _, _, lat, cost = finalize_metrics(self.name, self.default_model, prompt, text, t0)
                return ProviderResult(
                    provider=self.name,
                    model_name=self.default_model,
                    content=text,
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
                    content=f"Claude request failed: {exc}",
                    latency_ms=round((time.perf_counter() - t0) * 1000.0, 1),
                    status="error",
                    error_message=str(exc),
                    mode="live",
                )

        time.sleep(0.22)
        content = (
            f"### Claude Reasoning & Engineering (`{self.default_model}` • Sandbox Mode)\n\n"
            f"Aivy's Model Router selected **Claude** because your prompt emphasizes **{intent_label}**.\n\n"
            f"1. **Architectural Decomposition**: Break the problem into deterministic input validation, state orchestration, and idempotent persistence.\n"
            f"2. **Edge-Case Guardrails**: Enforce strict timeouts, structured error payloads, and zero secret exposure to client components.\n\n"
            f"```python\n# Reference pattern for: {prompt[:64]}\ndef orchestrate_step(state: dict) -> dict:\n    return {{**state, 'verified': True}}\n```"
        )
        in_t, out_t, lat, cost = finalize_metrics(self.name, self.default_model, prompt, content, t0)
        return ProviderResult(
            provider=self.name,
            model_name=self.default_model,
            content=content,
            input_tokens=in_t,
            output_tokens=out_t,
            latency_ms=lat,
            cost_usd=cost,
            mode="sandbox",
        )
