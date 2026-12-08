"""Gemini provider adapter (Multimodal & Fast Synthesis) with server-side key + sandbox fallback."""

from __future__ import annotations

import time
from typing import Callable, Optional

import httpx

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics


class GeminiProvider(BaseProvider):
    name = "Gemini"
    default_model = PROVIDERS["Gemini"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("GEMINI_API_KEY")

        if api_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.default_model}:generateContent?key={api_key}"
                resp = httpx.post(
                    url,
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                    timeout=30.0,
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                in_t, out_t, lat, cost = finalize_metrics(self.name, self.default_model, prompt, text, t0)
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
                    content=f"Gemini request failed: {exc}",
                    latency_ms=round((time.perf_counter() - t0) * 1000.0, 1),
                    status="error",
                    error_message=str(exc),
                    mode="live",
                )

        time.sleep(0.14)
        attach_note = f"Analyzed attached artifact `{attachment_path}`." if attachment_path else "Fast low-latency synthesis."
        content = (
            f"### Gemini Multimodal Output (`{self.default_model}` • Sandbox Mode)\n\n"
            f"- **Routing Rationale**: Selected **Gemini** for optimal cost/latency efficiency (`{intent_label}`).\n"
            f"- **Context**: {attach_note}\n"
            f"- **Summary**: Processed *\"{prompt[:110]}\"* with ultra-low latency and structured key points ready for downstream evaluation."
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
